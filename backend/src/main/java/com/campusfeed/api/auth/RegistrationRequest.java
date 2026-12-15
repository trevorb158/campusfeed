package com.campusfeed.api.auth;

import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.LoanStatus;
import com.campusfeed.api.domain.ResidenceStatus;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record RegistrationRequest(
        @NotBlank @Email @Size(max = 254) String email,
        @NotBlank @Size(min = 8, max = 72) String password,
        @NotBlank @Size(max = 120) String fullName,
        @NotBlank @Size(max = 40) String registrationNumber,
        @NotNull Long departmentId,
        @NotBlank @Size(max = 10) String levelCode,
        @NotNull Gender gender,
        @NotNull ResidenceStatus residence,
        @NotNull LoanStatus loanStatus) {
}
