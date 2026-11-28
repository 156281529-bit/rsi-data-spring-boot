package com.horsecoder.common.whuTalent.core;
import cc.eamon.open.flow.spring.config.FlowAutoConfiguration;
import cc.eamon.open.flow.spring.scanner.FlowScan;
import com.horsecoder.common.whuTalent.core.flow.FlowEngineController;
import com.horsecoder.common.whuTalent.core.flow.FlowEngineService;
import com.horsecoder.common.whuTalent.core.flow.CaseDefinitionsController;
import com.horsecoder.common.whuTalent.core.flow.Cases.code.FlowCodeCases;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.http.HttpMessageConvertersAutoConfiguration;
import org.springframework.boot.autoconfigure.jackson.JacksonAutoConfiguration;
import org.springframework.boot.autoconfigure.web.servlet.*;
import org.springframework.context.annotation.*;
@Configuration
@FlowScan(flowPackages={"com.horsecoder.common.whuTalent.core.flow"})
@Import({FlowAutoConfiguration.class, FlowEngineController.class, FlowEngineService.class,
  FlowCodeCases.class, CaseDefinitionsController.class, JacksonAutoConfiguration.class, ServletWebServerFactoryAutoConfiguration.class,
  DispatcherServletAutoConfiguration.class, HttpMessageConvertersAutoConfiguration.class,
  WebMvcAutoConfiguration.class})
public class Week4CasesStarter {
  public static void main(String[] args) {SpringApplication.run(Week4CasesStarter.class,args);}
}
