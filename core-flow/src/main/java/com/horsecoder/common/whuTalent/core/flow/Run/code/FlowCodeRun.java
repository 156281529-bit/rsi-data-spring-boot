package com.horsecoder.common.whuTalent.core.flow.Run.code;

import cc.eamon.open.flow.core.FlowEngine;
import cc.eamon.open.flow.core.stereotype.Flow;
import cc.eamon.open.flow.spring.FlowComponent;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.time.Instant;


/**
 * 运行
 * @com.horsecoder.common.whuTalent.flowTesting.core/FLOW_RUN
 * <p>
 * Author: horsecoder
 * Email: eamon@horsecoder.com
 */
@FlowComponent
public class FlowCodeRun {

    private final ObjectMapper mapper = new ObjectMapper();

    /**
     * 运行
     * FLOW_CODE_RUN
     *
     * @param structure 结构
     * @result result 运行结果
     */
    @Flow("FLOW_CODE_RUN")
    public void flowCodeRun(
            String structure
    ) throws IOException {
        JsonNode view = mapper.readTree(structure);
        if (view == null || !view.isObject()
                || !view.path("elements").isArray() || !view.path("links").isArray()) {
            throw new IllegalArgumentException("The diagram must contain elements and links arrays");
        }
        ObjectNode receipt = mapper.createObjectNode();
        receipt.put("service", "flowTesting-core");
        receipt.put("flow", "FLOW_RUN");
        receipt.put("viewId", view.path("id").asText());
        receipt.put("nodes", view.path("elements").size());
        receipt.put("links", view.path("links").size());
        receipt.put("receivedAt", Instant.now().toString());
        FlowEngine.instance().register("result", mapper.writeValueAsString(receipt));
    }


}
