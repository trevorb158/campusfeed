package com.campusfeed.api.auth;

public record AuthTokenResponse(String accessToken, String tokenType, long expiresIn, AccountResponse user) {
}
