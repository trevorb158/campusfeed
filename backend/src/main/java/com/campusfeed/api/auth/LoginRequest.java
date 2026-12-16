package com.campusfeed.api.auth;

import com.fasterxml.jackson.annotation.JsonAlias;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record LoginRequest(
        @NotBlank @Size(max = 254) @JsonAlias("email") String identifier,
        @NotBlank @Size(max = 72) String password) {
}
