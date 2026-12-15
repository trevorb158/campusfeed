package com.campusfeed.api.domain;

import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

public final class AudienceChoices {
    private AudienceChoices() {}

    public static void validate(Gender gender, LoanStatus funding, boolean required) {
        if (gender == Gender.OTHER || (required && gender == null)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Select Male or Female");
        }
        if ((funding != null && !funding.selectable()) || (required && funding == null)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "Select Private, HESLB loan or Government sponsored");
        }
    }
}
