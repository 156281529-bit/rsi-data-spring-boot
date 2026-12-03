package com.horsecoder.common.whuTalent.core.flow;

import cc.eamon.open.flow.config.builder.flow.FlowConfigBuilder;
import cc.eamon.open.flow.config.constants.FlowConstants;
import cc.eamon.open.flow.config.flow.FlowConfig;
import cc.eamon.open.flow.core.FlowEngine;
import com.horsecoder.common.whuTalent.core.flow.Run.code.CanvasExecutionTrace;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.*;

/** Registers validated canvas graphs into the real RSI-Flow engine. */
@Profile("cases")
@RestController
@RequestMapping("/api/canvas-engine")
public class CanvasEngineController {
    private static final String PREFIX = "@com.horsecoder.common.whuTalent.dataTesting.core/";
    private static final String BASELINE = PREFIX + "WEEK5_RUN_BASELINE";
    private static final String MATCH = PREFIX + "WEEK5_MATCH_EXPERIENCE";
    private static final String CANDIDATE = PREFIX + "WEEK5_RUN_CANDIDATE";
    private static final String VERIFY = PREFIX + "WEEK5_VERIFY";
    private static final String SUMMARY = PREFIX + "WEEK5_SUMMARIZE";
    private static final List<String> PRIMITIVES = Arrays.asList(BASELINE, MATCH, CANDIDATE, VERIFY, SUMMARY);
    private static final Set<String> INPUTS = names("structure", "expected", "experience");
    private static final Set<String> OUTPUTS = names("baselineReceipt", "candidateReceipt", "verification");
    private static final int MAX_GENERATED = 256;

    private final ObjectMapper mapper;
    private final CaseDefinitionsController cases;
    private int registeredCount;

    public CanvasEngineController(ObjectMapper mapper, CaseDefinitionsController cases) {
        this.mapper = mapper;
        this.cases = cases;
    }

    @GetMapping("/catalog")
    public JsonNode catalog() throws Exception {
        FlowEngine engine = FlowEngine.instance();
        try {
            Map<String, JsonNode> options = available(engine);
            ObjectNode result = mapper.createObjectNode();
            for (Map.Entry<String, JsonNode> entry : options.entrySet()) {
                JsonNode config = entry.getValue();
                ObjectNode skill = result.withArray("skills").addObject();
                skill.put("id", entry.getKey());
                skill.put("title", config.path("title").asText());
                skill.set("params", config.path("params"));
                skill.set("results", config.path("results"));
            }
            result.set("humanExample", config(engine, PREFIX + "WEEK5_HUMAN_EXAMPLE"));
            return result;
        } finally {
            engine.release();
        }
    }

    @PostMapping("/run")
    public JsonNode run(@RequestBody JsonNode request) throws Exception {
        JsonNode number = request.path("caseNumber");
        require(number.isInt() && number.asInt() >= 1 && number.asInt() <= 10, "Invalid case number");
        int caseNumber = number.asInt();
        JsonNode data = mapper.valueToTree(cases.definition(caseNumber)).path("case_definition");
        String id = request.path("flowId").asText();
        JsonNode flow = canonicalize(request.path("flow"), id);
        FlowEngine engine = FlowEngine.instance();
        List<String> order;
        try {
            Map<String, JsonNode> options = available(engine);
            order = validate(flow, options);
            register(engine, id, flow);
        } finally {
            engine.release();
        }

        CanvasExecutionTrace trace = new CanvasExecutionTrace();
        ObjectNode response = execute(id, caseNumber, data, trace);
        List<String> actual = trace.snapshot();
        List<String> planned = new ArrayList<>();
        for (String reference : order) planned.add(reference.substring(reference.lastIndexOf('/') + 1));
        if (!actual.equals(planned)) throw new IllegalStateException("Canvas execution order differs from the submitted graph");
        response.put("flowId", id);
        response.set("flow", flow);
        response.set("order", mapper.valueToTree(order));
        response.set("executedSkills", mapper.valueToTree(actual));
        response.put("executionId", UUID.randomUUID().toString());
        response.put("caseNumber", caseNumber);
        return response;
    }

    private ObjectNode execute(String id, int caseNumber, JsonNode data, CanvasExecutionTrace trace) throws Exception {
        FlowEngine engine = FlowEngine.instance();
        try {
            ObjectNode structure = mapper.createObjectNode().put("caseNumber", caseNumber);
            engine.register(FlowConstants.SCOPE_DEFAULT, "structure", structure.toString());
            engine.register(FlowConstants.SCOPE_DEFAULT, "expected", data.path("expected").asText());
            engine.register(FlowConstants.SCOPE_DEFAULT, "experience", data.path("adjustment").asText());
            engine.register(FlowConstants.SCOPE_DEFAULT, CanvasExecutionTrace.KEY, trace);
            engine.run(id);
            Map<String, Object> outputs = engine.retrieveFlowResults(id);
            ObjectNode result = mapper.createObjectNode();
            for (String key : OUTPUTS) {
                Object output = outputs.get(key);
                if (!(output instanceof String)) throw new IllegalStateException("Missing flow output " + key);
                result.set(key, mapper.readTree((String) output));
            }
            return result;
        } finally {
            engine.release();
        }
    }

    private JsonNode canonicalize(JsonNode proposal, String id) {
        require(proposal.isObject() && id.matches("@week5[.]generated/W5_[a-f0-9]{32}"), "Invalid generated flow");
        ObjectNode flow = proposal.deepCopy();
        flow.put("id", id);
        flow.put("name", id.substring(id.lastIndexOf('/') + 1));
        for (JsonNode node : flow.path("nodes")) {
            normalizeBindings(node.path("params"), "value", true);
            normalizeBindings(node.path("params"), "source", false);
            normalizeBindings(node.path("results"), "ref", false);
            normalizeBindings(node.path("results"), "target", false);
        }
        return flow;
    }

    private void normalizeBindings(JsonNode signature, String alias, boolean interpolation) {
        for (JsonNode field : signature) {
            require(field.isObject(), "Invalid skill signature entry");
            if (!field.has(alias)) continue;
            ObjectNode entry = (ObjectNode) field;
            String name = entry.path("name").asText();
            String sameBinding = interpolation ? "${" + name + "}" : name;
            require(!name.isEmpty() && sameBinding.equals(entry.path(alias).asText()), "Skill binding changes a parameter name");
            entry.remove(alias);
            if (!entry.has("type")) entry.put("type", "String");
            if (!entry.has("notnull")) entry.put("notnull", true);
        }
    }

    private synchronized void register(FlowEngine engine, String id, JsonNode flow) {
        require(!engine.getFlows().containsKey(id), "Generated flow ID already exists");
        require(registeredCount < MAX_GENERATED, "Restart the local service before registering more flows");
        engine.addFlow(flow.toString());
        if (!engine.getFlows().containsKey(id)) throw new IllegalStateException("Engine did not register the flow");
        registeredCount++;
    }

    private JsonNode config(FlowEngine engine, String id) throws Exception {
        FlowConfig flow = engine.getFlows().get(id);
        if (flow == null) throw new IllegalStateException("Unknown native flow " + id);
        return mapper.readTree(FlowConfigBuilder.toJSONString(flow));
    }

    private Map<String, JsonNode> available(FlowEngine engine) throws Exception {
        Map<String, JsonNode> options = new LinkedHashMap<>();
        for (String id : PRIMITIVES) options.put(id, config(engine, id));
        return options;
    }

    private List<String> validate(JsonNode flow, Map<String, JsonNode> options) {
        fields(flow, names("id", "name", "title", "type", "params", "results", "nodes", "routes"));
        String id = flow.path("id").asText();
        require(id.matches("@week5[.]generated/W5_[a-f0-9]{32}") && "flow".equals(flow.path("type").asText()),
                "Invalid generated flow ID or type");
        require(flow.path("name").asText().equals(id.substring(id.lastIndexOf('/') + 1)), "Flow name must match its ID");
        require(signature(flow.path("params")).equals(INPUTS), "Flow input signature does not match the case contract");
        require(signature(flow.path("results")).equals(OUTPUTS), "Flow output signature does not match the case contract");
        require(flow.path("nodes").isArray() && flow.path("nodes").size() > 0 && flow.path("nodes").size() <= 5,
                "Flow must have from one to five nodes");

        Map<String, JsonNode> nodes = new HashMap<>();
        for (JsonNode node : flow.path("nodes")) {
            fields(node, names("id", "title", "name", "type", "reference", "params", "results"));
            String nodeId = node.path("id").asText();
            require(nodeId.matches("[A-Za-z][A-Za-z0-9_]{0,47}") && !"start".equals(nodeId) && !"end".equals(nodeId),
                    "Invalid flow node ID");
            require(nodes.put(nodeId, node) == null, "Duplicate flow node");
        }
        require(flow.path("routes").isArray() && flow.path("routes").size() == nodes.size() + 1, "Routes must form one chain");
        Map<String, String> edges = new HashMap<>();
        for (JsonNode route : flow.path("routes")) {
            fields(route, names("source", "target", "condition"));
            require(!route.has("condition") || "true".equals(route.path("condition").asText()),
                    "This experiment uses unconditional routes");
            require(edges.put(route.path("source").asText(), route.path("target").asText()) == null, "Duplicate route source");
        }
        Set<String> values = new HashSet<>(INPUTS);
        List<String> order = new ArrayList<>();
        Set<String> visited = new HashSet<>();
        String current = edges.get("start");
        while (!"end".equals(current)) {
            JsonNode node = nodes.get(current);
            require(node != null && visited.add(current), "Routes contain a missing node or cycle");
            String reference = node.path("reference").asText();
            JsonNode nativeFlow = options.get(reference);
            require(nativeFlow != null && "flow".equals(node.path("type").asText()) && !order.contains(reference),
                    "Unknown or repeated native skill");
            Set<String> params = signature(node.path("params"));
            Set<String> outputs = signature(node.path("results"));
            require(params.equals(signature(nativeFlow.path("params"))) && outputs.equals(signature(nativeFlow.path("results"))),
                    "Skill signature differs from engine catalog");
            require(values.containsAll(params), "A node input has no matching earlier output");
            values.addAll(outputs);
            order.add(reference);
            current = edges.get(current);
        }
        require(visited.size() == nodes.size() && values.containsAll(OUTPUTS), "Incomplete routes or results");
        return order;
    }

    private static Set<String> signature(JsonNode array) {
        require(array.isArray(), "A parameter or result signature is missing");
        Set<String> fields = new HashSet<>();
        for (JsonNode entry : array) {
            fields(entry, names("name", "type", "title", "notnull"));
            String name = entry.path("name").asText();
            require(name.matches("[A-Za-z][A-Za-z0-9]{0,39}") && "String".equals(entry.path("type").asText())
                    && fields.add(name), "Invalid parameter or result signature");
        }
        return fields;
    }

    private static void fields(JsonNode object, Set<String> allowed) {
        require(object.isObject(), "Expected a JSON object");
        object.fieldNames().forEachRemaining(name -> require(allowed.contains(name), "Unsupported field: " + name));
    }

    private static Set<String> names(String... items) {
        return new HashSet<>(Arrays.asList(items));
    }

    private static void require(boolean condition, String description) {
        if (!condition) throw new ResponseStatusException(HttpStatus.UNPROCESSABLE_ENTITY, description);
    }
}
