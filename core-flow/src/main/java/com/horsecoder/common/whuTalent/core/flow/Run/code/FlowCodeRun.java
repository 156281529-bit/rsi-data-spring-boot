package com.horsecoder.common.whuTalent.core.flow.Run.code;

import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONObject;
import cc.eamon.open.flow.core.FlowEngine;
import cc.eamon.open.flow.core.stereotype.Flow;
import cc.eamon.open.flow.spring.FlowComponent;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;


/**
 * 运行
 * @com.horsecoder.common.whuTalent.dataTesting.core/FLOW_RUN
 * <p>
 * Author: horsecoder
 * Email: eamon@horsecoder.com
 */
@FlowComponent
public class FlowCodeRun {

    /**
     * 运行
     * FLOW_CODE_RUN
     *
     * @param structure 结构
     * @result result 结果
     */
    @Flow("FLOW_CODE_RUN")
    public void flowCodeRun(String structure) throws IOException, InterruptedException {
        register("result", execute(structure, null, "FLOW_CODE_RUN"));
    }

    @Flow("WEEK5_RUN_BASELINE")
    public void runBaseline(String structure) throws IOException, InterruptedException {
        register("baselineReceipt", execute(structure, "before", "WEEK5_RUN_BASELINE"));
        CanvasExecutionTrace.record("WEEK5_RUN_BASELINE");
    }

    @Flow("WEEK5_RUN_CANDIDATE")
    public void runCandidate(String structure) throws IOException, InterruptedException {
        register("candidateReceipt", execute(structure, "after", "WEEK5_RUN_CANDIDATE"));
        CanvasExecutionTrace.record("WEEK5_RUN_CANDIDATE");
    }

    @Flow("WEEK5_MATCH_EXPERIENCE")
    public void matchExperience(String baselineReceipt, String expected, String experience) {
        String before = JSON.parseObject(baselineReceipt).getString("output");
        if (expected.equals(before)) {
            throw new IllegalStateException("No failure observed on the fixed public input");
        }
        FlowEngine.instance().register("experienceNote", experience);
        CanvasExecutionTrace.record("WEEK5_MATCH_EXPERIENCE");
    }

    @Flow("WEEK5_VERIFY")
    public void verify(String baselineReceipt, String candidateReceipt, String expected) {
        JSONObject baseline = JSON.parseObject(baselineReceipt);
        JSONObject candidate = JSON.parseObject(candidateReceipt);
        if (!baseline.getInteger("case_id").equals(candidate.getInteger("case_id"))) {
            throw new IllegalArgumentException("Cannot compare receipts from different cases");
        }
        JSONObject result = new JSONObject();
        result.put("before", baseline.getString("output"));
        result.put("after", candidate.getString("output"));
        result.put("expected", expected);
        result.put("passed", expected.equals(candidate.getString("output")));
        register("verification", result);
        CanvasExecutionTrace.record("WEEK5_VERIFY");
    }

    @Flow("WEEK5_SUMMARIZE")
    public void summarize(String verification) {
        JSONObject values = JSON.parseObject(verification);
        String detail = String.format("before=%s; after=%s; expected=%s; passed=%s",
                values.getString("before"), values.getString("after"), values.getString("expected"),
                values.getBoolean("passed"));
        FlowEngine.instance().register("summary", detail);
        CanvasExecutionTrace.record("WEEK5_SUMMARIZE");
    }

    private void register(String name, JSONObject result) {
        FlowEngine.instance().register(name, result.toJSONString());
    }

    private JSONObject execute(String structure, String side, String node) throws IOException, InterruptedException {
        JSONObject request = JSON.parseObject(structure);
        Object caseNumber = request == null ? null : request.get("caseNumber");
        if (!(caseNumber instanceof Integer) || (int) caseNumber < 1 || (int) caseNumber > 10) {
            throw new IllegalArgumentException("caseNumber must be an integer from 1 through 10");
        }
        Path output = Files.createTempFile("case-result-", ".json");
        Process process = null;
        try {
            String python = System.getenv().getOrDefault("PYTHON_EXECUTABLE", "python");
            List<String> command = new ArrayList<>(Arrays.asList(
                    python, "-B", "case-workbench/replay.py", "--case", caseNumber.toString()));
            if (side != null) {
                command.add("--side");
                command.add(side);
            }
            process = new ProcessBuilder(command)
                    .redirectOutput(output.toFile()).redirectError(ProcessBuilder.Redirect.INHERIT).start();
            if (!process.waitFor(30, TimeUnit.SECONDS)) {
                throw new IllegalStateException("Case replay timed out");
            }
            if (process.exitValue() != 0) {
                throw new IllegalStateException("Case replay process returned " + process.exitValue());
            }
            JSONObject result = JSON.parseObject(new String(Files.readAllBytes(output), StandardCharsets.UTF_8));
            result.put("mode", "live_rsi_flow");
            result.put("backend_node", node);
            result.put("invocation", UUID.randomUUID().toString());
            return result;
        } finally {
            if (process != null && process.isAlive()) {
                process.destroyForcibly();
            }
            Files.deleteIfExists(output);
        }
    }


}
