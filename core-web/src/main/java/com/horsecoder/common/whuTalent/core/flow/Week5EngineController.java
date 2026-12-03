package com.horsecoder.common.whuTalent.core.flow;

import cc.eamon.open.flow.config.builder.flow.FlowConfigBuilder;
import cc.eamon.open.flow.config.constants.FlowConstants;
import cc.eamon.open.flow.config.flow.FlowConfig;
import cc.eamon.open.flow.core.FlowEngine;
import com.horsecoder.common.whuTalent.core.flow.Run.code.CanvasExecutionTrace;
import com.horsecoder.common.whuTalent.core.flow.Run.code.FlowCodeRun;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/** Registers validated Week 5 graphs into the real RSI-Flow engine. */
@Profile("cases")
@RestController
@RequestMapping("/api/week5-engine")
public class Week5EngineController {
    private static final String PREFIX = "@com.horsecoder.common.whuTalent.dataTesting.core/";
    private static final String BASELINE = PREFIX + "WEEK5_RUN_BASELINE";
    private static final String MATCH = PREFIX + "WEEK5_MATCH_EXPERIENCE";
    private static final String CANDIDATE = PREFIX + "WEEK5_RUN_CANDIDATE";
    private static final String VERIFY = PREFIX + "WEEK5_VERIFY";
    private static final String SUMMARY = PREFIX + "WEEK5_SUMMARIZE";
    private static final String OPTIMISTIC_REUSE = PREFIX + "WEEK5_OPTIMISTIC_REUSE";
    private static final String CANDIDATE_TIMEOUT = PREFIX + "WEEK5_CANDIDATE_TIMEOUT_CONTROL";
    private static final List<String> PRIMITIVES = Arrays.asList(BASELINE, MATCH, CANDIDATE, VERIFY, SUMMARY);
    private static final Set<String> INPUTS = names("structure", "expected", "experience");
    private static final Set<String> OUTPUTS = names("baselineReceipt", "candidateReceipt", "verification");
    private static final Set<String> EXTENDED_OUTPUTS = names("baselineReceipt", "candidateReceipt", "verification", "summary");
    private static final int MAX_GENERATED = 256;
    private static final String NO_FAILURE = "No failure observed on the fixed public input";

    private final ObjectMapper mapper;
    private final CaseDefinitionsController cases;
    private final Map<String, Integer> verified = new ConcurrentHashMap<>();
    private int registeredCount;

    public Week5EngineController(ObjectMapper mapper, CaseDefinitionsController cases) {
        this.mapper = mapper;
        this.cases = cases;
    }

    @GetMapping("/catalog")
    public JsonNode catalog(@RequestParam(required = false) String parent) throws Exception {
        FlowEngine engine = FlowEngine.instance();
        try {
            Map<String, JsonNode> options = available(engine, parent);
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
        require(number.isInt() && number.asInt() >= 1 && number.asInt() <= 31, "Invalid case number");
        int caseNumber = number.asInt();
        String mode = request.path("mode").asText();
        boolean canvas = "canvas".equals(mode);
        require(canvas || "baseline".equals(mode) || "guided".equals(mode) || "recursive".equals(mode), "Invalid experiment mode");
        String parent = "recursive".equals(mode) ? request.path("parent").asText() : null;
        require(parent == null || Objects.equals(verified.get(parent), caseNumber), "Parent must be a verified flow for this case");
        JsonNode data = mapper.valueToTree(cases.definition(caseNumber)).path("case_definition");
        boolean suite = request.path("suite").asBoolean();
        String probe = request.path("probe").asText(null);
        boolean negativeControl = request.path("negativeControl").asBoolean();
        boolean timeoutControl = request.path("timeoutControl").asBoolean();
        boolean checkApplicability = request.path("checkApplicability").asBoolean();
        boolean reuseBaseline = request.path("reuseBaseline").asBoolean();
        boolean guided = "guided".equals(mode);
        require(!canvas || (!suite && probe == null && !negativeControl), "Canvas uses the fixed case input");
        require(!suite || (parent != null && data.path("regression").isObject()), "Suite requires a verified parent and fixed regression input");
        require(probe == null || (!suite && ("regression".equals(probe) || "acceptance".equals(probe))
                && data.path(probe).isObject()), "Unknown independent probe");
        require(!negativeControl || (caseNumber == 11 && "baseline".equals(mode) && probe == null), "Invalid negative control scope");
        require(!timeoutControl || (caseNumber == 11 && "baseline".equals(mode) && probe == null && !negativeControl),
                "Invalid timeout control scope");
        require(!checkApplicability || ((guided || "baseline".equals(mode)) && !negativeControl && !timeoutControl),
                "Applicability check requires a standalone baseline or guided graph");
        require(!reuseBaseline || checkApplicability, "Baseline reuse requires checking the same input");
        String id = request.path("flowId").asText();
        JsonNode flow = canonicalize(request.path("flow"), id);
        ObjectNode applicability = null;
        String checkedReceipt = null;
        FlowEngine engine = FlowEngine.instance();
        List<String> order;
        try {
            Map<String, JsonNode> options = available(engine, parent);
            if (negativeControl) options.put(OPTIMISTIC_REUSE, config(engine, OPTIMISTIC_REUSE));
            if (timeoutControl) options.put(CANDIDATE_TIMEOUT, config(engine, CANDIDATE_TIMEOUT));
            order = validate(flow, options, checkApplicability ? "baseline" : mode, parent);
            if (checkApplicability) {
                bindInput(engine, caseNumber, data, probe);
                engine.run(BASELINE);
                Object output = engine.retrieveFlowResults(BASELINE).get("baselineReceipt");
                if (!(output instanceof String)) throw new IllegalStateException("Missing baseline observation");
                if (reuseBaseline) checkedReceipt = (String) output;
                JsonNode observed = mapper.readTree((String) output);
                JsonNode fixture = probe == null ? data : data.path(probe);
                boolean matches = observed.path("output").isTextual()
                        && fixture.path("expected").asText().equals(observed.path("output").asText());
                applicability = mapper.createObjectNode().put("baselineMatchesExpected", matches)
                        .put("baselineInvocation", observed.path("invocation").asText());
                applicability.set("baselineOutput", observed.path("output"));
                if (observed.has("execution_error")) applicability.set("baselineError", observed.get("execution_error"));
                applicability.set("proposedOrder", mapper.valueToTree(order));
                boolean corrected = matches && order.contains(MATCH);
                if (corrected) removeMismatchGate(flow);
                if (corrected || (guided && !matches)) {
                    order = validate(flow, options, matches ? "baseline" : mode, parent);
                }
                applicability.put("removedMismatchGate", corrected);
            }
            register(engine, id, flow);
        } finally {
            engine.release();
        }

        CanvasExecutionTrace trace = canvas ? new CanvasExecutionTrace() : null;
        ObjectNode response = execute(id, caseNumber, data, probe, parent != null, trace, checkedReceipt);
        response.put("flowId", id);
        response.set("flow", flow);
        response.set("order", mapper.valueToTree(order));
        if (applicability != null) {
            JsonNode recorded = response.path("baselineReceipt");
            require(Objects.equals(applicability.path("baselineOutput"), recorded.path("output"))
                            && Objects.equals(applicability.path("baselineError"), recorded.path("execution_error")),
                    "Baseline observation changed after the applicability check");
            boolean reused = applicability.path("baselineInvocation").asText()
                    .equals(response.path("baselineReceipt").path("invocation").asText());
            require(reused == reuseBaseline, "Baseline execution did not match the requested reuse policy");
            applicability.put("baselineReused", reused);
            response.set("applicability", applicability);
        }
        if (trace != null) {
            List<String> actual = trace.snapshot();
            List<String> planned = new ArrayList<>();
            for (String reference : order) planned.add(reference.substring(reference.lastIndexOf('/') + 1));
            if (!actual.equals(planned)) throw new IllegalStateException("Canvas execution order differs from the submitted graph");
            response.set("executedSkills", mapper.valueToTree(actual));
            response.put("executionId", UUID.randomUUID().toString());
            response.put("caseNumber", caseNumber);
        }
        if (parent == null && probe == null && response.path("verification").path("passed").asBoolean()) {
            verified.put(id, caseNumber);
        }
        if (suite) attachSuite(response, id, caseNumber, data);
        return response;
    }

    private ObjectNode execute(String id, int caseNumber, JsonNode data, String probe, boolean summarize,
                               CanvasExecutionTrace trace, String checkedReceipt) throws Exception {
        FlowEngine engine = FlowEngine.instance();
        try {
            bindInput(engine, caseNumber, data, probe);
            if (trace != null) engine.register(FlowConstants.SCOPE_DEFAULT, CanvasExecutionTrace.KEY, trace);
            if (checkedReceipt != null) engine.register(FlowConstants.SCOPE_DEFAULT, FlowCodeRun.CHECKED_BASELINE_RECEIPT, checkedReceipt);
            engine.run(id);
            Map<String, Object> outputs = engine.retrieveFlowResults(id);
            ObjectNode result = mapper.createObjectNode();
            for (String key : OUTPUTS) {
                Object output = outputs.get(key);
                if (!(output instanceof String)) throw new IllegalStateException("Missing flow output " + key);
                result.set(key, mapper.readTree((String) output));
            }
            if (summarize) {
                require(outputs.get("summary") instanceof String, "Recursive extension did not produce a summary");
                result.put("summary", (String) outputs.get("summary"));
            }
            return result;
        } finally {
            engine.release();
        }
    }

    private void bindInput(FlowEngine engine, int caseNumber, JsonNode data, String probe) {
        ObjectNode structure = mapper.createObjectNode().put("caseNumber", caseNumber);
        if (probe != null) structure.put("probe", probe);
        JsonNode fixture = probe == null ? data : data.path(probe);
        engine.register(FlowConstants.SCOPE_DEFAULT, "structure", structure.toString());
        engine.register(FlowConstants.SCOPE_DEFAULT, "expected", fixture.path("expected").asText());
        engine.register(FlowConstants.SCOPE_DEFAULT, "experience", data.path("adjustment").asText());
    }

    private static void removeMismatchGate(JsonNode flow) {
        ArrayNode nodes = (ArrayNode) flow.path("nodes");
        ArrayNode routes = (ArrayNode) flow.path("routes");
        for (int index = 0; index < nodes.size(); index++) {
            JsonNode node = nodes.get(index);
            if (!MATCH.equals(node.path("reference").asText())) continue;
            String id = node.path("id").asText();
            Set<String> produced = signature(node.path("results"));
            require(Collections.disjoint(signature(flow.path("results")), produced), "The experience output is required by the flow");
            for (JsonNode other : nodes) {
                if (other != node) require(Collections.disjoint(signature(other.path("params")), produced),
                        "The experience output is required by another node");
            }
            ObjectNode incoming = null;
            int outgoing = -1;
            for (int edge = 0; edge < routes.size(); edge++) {
                JsonNode route = routes.get(edge);
                if (id.equals(route.path("target").asText())) incoming = (ObjectNode) route;
                if (id.equals(route.path("source").asText())) outgoing = edge;
            }
            if (incoming == null || outgoing < 0) throw new IllegalStateException("Validated chain has no gate edges");
            incoming.put("target", routes.get(outgoing).path("target").asText());
            routes.remove(outgoing);
            nodes.remove(index);
            return;
        }
    }

    private void attachSuite(ObjectNode response, String id, int caseNumber, JsonNode data) throws Exception {
        ObjectNode anchor = mapper.createObjectNode().put("fixture", "anchor");
        for (String key : OUTPUTS) anchor.set(key, response.get(key).deepCopy());
        anchor.put("summary", response.path("summary").asText());
        ObjectNode regression;
        try {
            regression = execute(id, caseNumber, data, "regression", true, null, null);
        } catch (Exception error) {
            regression = mapper.createObjectNode();
            boolean decisionGate = false;
            for (Throwable cause = error; cause != null && cause.getCause() != cause; cause = cause.getCause()) {
                if (cause.getMessage() != null && cause.getMessage().contains(NO_FAILURE)) decisionGate = true;
            }
            regression.put("failure", decisionGate ? "baseline_already_correct" : "engine_error");
            regression.put("reason", decisionGate ? NO_FAILURE : error.toString());
            regression.putObject("verification").put("passed", false)
                    .put("expected", data.path("regression").path("expected").asText());
        }
        regression.put("fixture", "regression");
        response.putArray("suite").add(anchor).add(regression);
        ((ObjectNode) response.get("verification")).put("passed",
                anchor.path("verification").path("passed").asBoolean() && regression.path("verification").path("passed").asBoolean());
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

    private Map<String, JsonNode> available(FlowEngine engine, String parent) throws Exception {
        Map<String, JsonNode> options = new LinkedHashMap<>();
        for (String id : PRIMITIVES) options.put(id, config(engine, id));
        if (parent != null) {
            require(verified.containsKey(parent), "Parent flow has not been verified");
            options.put(parent, config(engine, parent));
        }
        return options;
    }

    private List<String> validate(JsonNode flow, Map<String, JsonNode> options, String mode, String parent) {
        fields(flow, names("id", "name", "title", "type", "params", "results", "nodes", "routes"));
        String id = flow.path("id").asText();
        require(id.matches("@week5[.]generated/W5_[a-f0-9]{32}") && "flow".equals(flow.path("type").asText()),
                "Invalid generated flow ID or type");
        require(flow.path("name").asText().equals(id.substring(id.lastIndexOf('/') + 1)), "Flow name must match its ID");
        require(signature(flow.path("params")).equals(INPUTS), "Flow input signature does not match the case contract");
        Set<String> results = parent == null ? OUTPUTS : EXTENDED_OUTPUTS;
        require(signature(flow.path("results")).equals(results), "Flow output signature does not match the case contract");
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
        require(visited.size() == nodes.size() && values.containsAll(results), "Incomplete routes or results");
        if ("guided".equals(mode)) {
            require(order.contains(MATCH) && order.indexOf(MATCH) < order.indexOf(CANDIDATE),
                    "Human structure requires matching failure evidence before the one candidate");
        }
        if (parent != null) {
            require(order.equals(Arrays.asList(parent, SUMMARY)), "Use the verified parent and extend it with the summary skill");
        }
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
