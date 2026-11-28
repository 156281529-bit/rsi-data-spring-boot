package com.horsecoder.common.whuTalent.core.flow.Cases.code;

import cc.eamon.open.flow.core.FlowEngine;
import cc.eamon.open.flow.core.stereotype.Flow;
import cc.eamon.open.flow.spring.FlowComponent;


import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;

@FlowComponent
public class FlowCodeCases {
    @Flow("WEEK4_RUN_CASE_1")
    public void case1() throws Exception { execute(1); }

    @Flow("WEEK4_RUN_CASE_2")
    public void case2() throws Exception { execute(2); }

    @Flow("WEEK4_RUN_CASE_3")
    public void case3() throws Exception { execute(3); }

    @Flow("WEEK4_RUN_CASE_4")
    public void case4() throws Exception { execute(4); }

    @Flow("WEEK4_RUN_CASE_5")
    public void case5() throws Exception { execute(5); }

    @Flow("WEEK4_RUN_CASE_6")
    public void case6() throws Exception { execute(6); }

    @Flow("WEEK4_RUN_CASE_7")
    public void case7() throws Exception { execute(7); }

    @Flow("WEEK4_RUN_CASE_8")
    public void case8() throws Exception { execute(8); }

    @Flow("WEEK4_RUN_CASE_9")
    public void case9() throws Exception { execute(9); }

    @Flow("WEEK4_RUN_CASE_10")
    public void case10() throws Exception { execute(10); }

    private void execute(int number) throws Exception {
        Path root = Paths.get(System.getProperty("user.dir"));
        Path output = Files.createTempFile("case-result-", ".json");
        Path errors = Files.createTempFile("case-error-", ".txt");
        Process process = null;
        try {
            String python = System.getenv().getOrDefault("PYTHON_EXECUTABLE", "python");
            process = new ProcessBuilder(python, "-B", "case-workbench/replay.py", "--case", Integer.toString(number))
                .directory(root.toFile()).redirectOutput(output.toFile()).redirectError(errors.toFile()).start();
            if (!process.waitFor(30, TimeUnit.SECONDS)) throw new IllegalStateException("Case replay timed out");
            if (process.exitValue() != 0) throw new IllegalStateException(
                new String(Files.readAllBytes(errors), StandardCharsets.UTF_8));
            com.alibaba.fastjson.JSONObject result = com.alibaba.fastjson.JSON.parseObject(
                new String(Files.readAllBytes(output), StandardCharsets.UTF_8));
            result.put("mode", "live_rsi_flow");
            result.put("invocation", java.util.UUID.randomUUID().toString());
            FlowEngine.instance().register("result", result.toJSONString());
        } finally {
            if (process != null && process.isAlive()) process.destroyForcibly();
            Files.deleteIfExists(output);
            Files.deleteIfExists(errors);
        }
    }
}
