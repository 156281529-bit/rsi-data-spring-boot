package com.horsecoder.common.whuTalent.core.flow;

import cc.eamon.open.flow.config.constants.FlowConstants;
import cc.eamon.open.flow.core.FlowEngine;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;

@Profile("cases")
@RestController
@RequestMapping("/api/week5-full")
public class FullBenchmarkController {
    private static final String FLOW = "@com.horsecoder.common.whuTalent.dataTesting.core/WEEK5_FULL_JUDGE";
    private final ObjectMapper mapper;

    public FullBenchmarkController(ObjectMapper mapper) {
        this.mapper = mapper;
    }

    @GetMapping("/{task}")
    public JsonNode definition(@PathVariable String task, @RequestParam(defaultValue = "false") boolean includeBaseline) throws Exception {
        Path root = taskRoot(task);
        ObjectNode result = (ObjectNode) mapper.readTree(root.resolve("prompts").resolve(task + ".json").toFile());
        Path baseline = candidate(root, task, "baseline");
        result.put("has_baseline", Files.isRegularFile(baseline));
        result.put("has_revision", Files.isRegularFile(candidate(root, task, "revision")));
        if (includeBaseline && Files.isRegularFile(baseline)) {
            result.put("baseline_code", new String(Files.readAllBytes(baseline), StandardCharsets.UTF_8));
        }
        return result;
    }

    @PostMapping("/{task}/judge")
    public JsonNode judge(@PathVariable String task, @RequestBody JsonNode body) throws Exception {
        Path root = taskRoot(task);
        String stage = body.path("stage").asText();
        if (!("baseline".equals(stage) || "revision".equals(stage))) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown candidate stage");
        }
        Path path = candidate(root, task, stage);
        JsonNode code = body.path("code");
        if (!code.isMissingNode()) {
            if (!code.isTextual() || code.asText().trim().isEmpty() || code.asText().length() > 120000) {
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid candidate program");
            }
            if (Files.exists(path)) throw new ResponseStatusException(HttpStatus.CONFLICT, "Candidate is already frozen");
            Files.write(path, code.asText().getBytes(StandardCharsets.UTF_8), StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE);
        }
        if (!Files.isRegularFile(path)) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Candidate is unavailable");
        ObjectNode request = mapper.createObjectNode().put("task_id", task).put("stage", stage);
        FlowEngine engine = FlowEngine.instance();
        try {
            engine.register(FlowConstants.SCOPE_DEFAULT, "structure", request.toString());
            engine.run(FLOW);
            Object output = engine.retrieveFlowResults(FLOW).get("judgeReceipt");
            if (!(output instanceof String)) throw new IllegalStateException("Native judge did not return a receipt");
            return mapper.readTree((String) output);
        } finally {
            engine.release();
        }
    }

    private Path taskRoot(String task) {
        String directory = System.getenv("WEEK5_FULL_JOB_DIR");
        if (directory == null || directory.isEmpty()) throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "Full benchmark is disabled");
        Path root = Paths.get(directory).toAbsolutePath().normalize();
        if (!task.matches("[A-Za-z0-9_]{1,32}") || !Files.isRegularFile(root.resolve("prompts").resolve(task + ".json"))) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Unknown frozen task");
        }
        return root;
    }

    private Path candidate(Path root, String task, String stage) {
        return root.resolve("programs").resolve(task + "-" + stage + ".py");
    }
}
