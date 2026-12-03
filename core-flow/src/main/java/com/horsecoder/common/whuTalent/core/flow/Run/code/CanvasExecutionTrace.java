package com.horsecoder.common.whuTalent.core.flow.Run.code;

import cc.eamon.open.flow.config.constants.FlowConstants;
import cc.eamon.open.flow.core.FlowEngine;

import java.util.ArrayList;
import java.util.List;

/** Captures the completed native events of a single canvas request. */
public final class CanvasExecutionTrace {
    public static final String KEY = "canvasExecutionTrace";
    private final List<String> skills = new ArrayList<>();

    static void record(String skill) {
        Object trace = FlowEngine.instance().retrieve(FlowConstants.SCOPE_DEFAULT, KEY);
        if (trace instanceof CanvasExecutionTrace) {
            ((CanvasExecutionTrace) trace).skills.add(skill);
        }
    }

    public List<String> snapshot() {
        return new ArrayList<>(skills);
    }
}
