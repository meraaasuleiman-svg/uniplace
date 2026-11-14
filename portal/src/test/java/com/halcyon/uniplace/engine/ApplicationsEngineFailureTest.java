package com.halcyon.uniplace.engine;

import com.github.tomakehurst.wiremock.junit5.WireMockRuntimeInfo;
import com.github.tomakehurst.wiremock.junit5.WireMockTest;
import com.halcyon.uniplace.service.SettingsService;
import org.junit.jupiter.api.Test;
import org.springframework.web.client.RestClient;
import static com.github.tomakehurst.wiremock.client.WireMock.*;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.*;

@WireMockTest
class ApplicationsEngineFailureTest {
    @Test void TC_APP_018_REL_01_engineFailureMustNotGrantEligibility(WireMockRuntimeInfo wm) {
        SettingsService settings = mock(SettingsService.class);
        when(settings.engineBaseUrl()).thenReturn("http://127.0.0.1:" + wm.getHttpPort() + "/api/v1");
        EngineClient client = new EngineClient(RestClient.builder(), settings);
        stubFor(post(urlEqualTo("/api/v1/eligibility")).willReturn(aResponse().withStatus(503)));
        assertThrows(EngineUnavailableException.class,
                () -> client.checkEligibility(new EngineDtos.EligibilityRequest()));
    }
}
