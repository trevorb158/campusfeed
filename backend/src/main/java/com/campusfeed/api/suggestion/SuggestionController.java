package com.campusfeed.api.suggestion;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/staff/audience-suggestions")
public class SuggestionController {
    private final SuggestionService service;

    public SuggestionController(SuggestionService service) {
        this.service = service;
    }

    public record Request(@NotBlank @Size(max = 180) String title,
                          @NotBlank @Size(max = 10000) String body) {}

    @PostMapping
    public SuggestionService.Result suggest(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody Request request) {
        return service.suggest(Long.valueOf(jwt.getSubject()), request);
    }
}
