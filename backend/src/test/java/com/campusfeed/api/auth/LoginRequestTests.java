package com.campusfeed.api.auth;

import static org.assertj.core.api.Assertions.assertThat;

import jakarta.validation.Validation;
import org.junit.jupiter.api.Test;

class LoginRequestTests {
    @Test
    void usernamesAndAdmissionNumbersDoNotRequireEmail() {
        try (var factory = Validation.buildDefaultValidatorFactory()) {
            var validator = factory.getValidator();
            assertThat(validator.validate(new LoginRequest("ICTHOD", "password"))).isEmpty();
            assertThat(validator.validate(new LoginRequest("CF-ICT-L4-H", "password"))).isEmpty();
            assertThat(validator.validate(new LoginRequest(" ", "password"))).isNotEmpty();
        }
    }
}
