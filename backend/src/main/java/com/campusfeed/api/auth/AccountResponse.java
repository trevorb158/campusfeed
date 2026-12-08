package com.campusfeed.api.auth;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;

public record AccountResponse(Long id, String email, String fullName, AccountRole role) {
    public static AccountResponse from(UserAccount account) {
        return new AccountResponse(account.getId(), account.getEmail(), account.getFullName(), account.getRole());
    }
}
