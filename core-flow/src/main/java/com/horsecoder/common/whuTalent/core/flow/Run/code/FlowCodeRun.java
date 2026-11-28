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
        JSONObject request = JSON.parseObject(structure);
        Object caseNumber = request == null ? null : request.get("caseNumber");
        if (!(caseNumber instanceof Integer) || (int) caseNumber < 1 || (int) caseNumber > 10) {
            throw new IllegalArgumentException("caseNumber must be an integer from 1 through 10");
        }
        Path output = Files.createTempFile("case-result-", ".json");
        Process process = null;
        try {
            String python = System.getenv().getOrDefault("PYTHON_EXECUTABLE", "python");
            process = new ProcessBuilder(python, "-B", "case-workbench/replay.py", "--case", caseNumber.toString())
                    .redirectOutput(output.toFile()).redirectError(ProcessBuilder.Redirect.INHERIT).start();
            if (!process.waitFor(30, TimeUnit.SECONDS)) {
                throw new IllegalStateException("Case replay timed out");
            }
            if (process.exitValue() != 0) {
                throw new IllegalStateException("Case replay process returned " + process.exitValue());
            }
            JSONObject result = JSON.parseObject(new String(Files.readAllBytes(output), StandardCharsets.UTF_8));
            result.put("mode", "live_rsi_flow");
            result.put("backend_node", "FLOW_CODE_RUN");
            result.put("invocation", UUID.randomUUID().toString());
            FlowEngine.instance().register("result", result.toJSONString());
        } finally {
            if (process != null && process.isAlive()) {
                process.destroyForcibly();
            }
            Files.deleteIfExists(output);
        }
    }


}
