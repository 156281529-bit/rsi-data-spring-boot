package com.horsecoder.common.whuTalent.core.flow;

import com.alibaba.fastjson.JSON;
import java.nio.charset.StandardCharsets;
import org.springframework.core.io.ClassPathResource;
import org.springframework.util.StreamUtils;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.http.HttpStatus;

@RestController
public class CaseDefinitionsController {
    @GetMapping("/api/cases/{number}")
    public Object definition(@PathVariable int number) throws Exception {
        if (number < 1 || number > 31) throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        String directory = number <= 10 ? "flow/week4-case/" : number <= 19 ? "week5-transfer/" : "week5-prospective/";
        ClassPathResource resource = new ClassPathResource(directory + "case" + number + ".json");
        try (java.io.InputStream stream = resource.getInputStream()) {
            return JSON.parse(StreamUtils.copyToString(stream, StandardCharsets.UTF_8));
        }
    }
}
