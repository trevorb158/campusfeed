package com.campusfeed.api.staff;

import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.LoanStatus;
import com.campusfeed.api.domain.ResidenceStatus;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record StudentManagementRequest(
        @Email @Size(max = 254) String email,
        @NotBlank @Pattern(regexp = "[A-Za-z0-9][A-Za-z0-9./_-]{0,39}") String registrationNumber,
        @NotBlank @Size(max = 120) String fullName,
        @NotBlank @Size(max = 10) String levelCode,
        @NotNull Gender gender,
        @NotNull ResidenceStatus residence,
        @NotNull LoanStatus loanStatus,
        @Size(min = 8, max = 72) String initialPassword) {}
