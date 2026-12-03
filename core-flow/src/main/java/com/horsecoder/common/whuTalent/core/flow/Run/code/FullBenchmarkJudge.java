package com.horsecoder.common.whuTalent.core.flow.Run.code;

import cc.eamon.open.flow.core.FlowEngine;
import cc.eamon.open.flow.core.stereotype.Flow;
import cc.eamon.open.flow.spring.FlowComponent;
import com.alibaba.fastjson.JSON;
import com.alibaba.fastjson.JSONObject;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

@FlowComponent
public class FullBenchmarkJudge {
    @Flow("WEEK5_FULL_JUDGE_EVENT")
    public void judge(String structure) throws Exception {
        JSONObject request = JSON.parseObject(structure);
        String task = request.getString("task_id");
        String stage = request.getString("stage");
        if (task == null || !task.matches("[A-Za-z0-9_]{1,32}") || !("baseline".equals(stage) || "revision".equals(stage))) {
            throw new IllegalArgumentException("Unknown benchmark task or stage");
        }
        String script = System.getenv("WEEK5_FULL_JUDGE_SCRIPT");
        if (script == null || script.isEmpty()) throw new IllegalStateException("Official benchmark judge is not configured");
        String python = System.getenv().getOrDefault("PYTHON_EXECUTABLE", "python");
        Path output = Files.createTempFile("full-benchmark-", ".json");
        Process process = null;
        try {
            process = new ProcessBuilder(python, "-B", "-X", "utf8", script, "--task", task, "--stage", stage)
                    .redirectOutput(output.toFile()).redirectError(ProcessBuilder.Redirect.INHERIT).start();
            if (!process.waitFor(450, TimeUnit.SECONDS)) throw new IllegalStateException("Official judge timed out");
            if (process.exitValue() != 0) throw new IllegalStateException("Official judge returned no verdict");
            JSONObject receipt = JSON.parseObject(new String(Files.readAllBytes(output), StandardCharsets.UTF_8));
            if (!task.equals(receipt.getString("task_id")) || !stage.equals(receipt.getString("stage"))) {
                throw new IllegalStateException("Official judge used a different task or stage");
            }
            receipt.put("native_node", "WEEK5_FULL_JUDGE_EVENT");
            receipt.put("invocation", UUID.randomUUID().toString());
            FlowEngine.instance().register("judgeReceipt", receipt.toJSONString());
        } finally {
            if (process != null && process.isAlive()) process.destroyForcibly();
            Files.deleteIfExists(output);
        }
    }
}
