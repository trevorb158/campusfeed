package com.campusfeed.api.auth;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class StudentProfileService {

    private final AuthService authService;

    public StudentProfileService(AuthService authService) {
        this.authService = authService;
    }

    @Transactional(readOnly = true)
    public StudentProfileResponse get(Long studentId) {
        return StudentProfileResponse.from(studentAccount(studentId));
    }

    private UserAccount studentAccount(Long studentId) {
        UserAccount account = authService.activeAccount(studentId);
        if (account.getRole() != AccountRole.STUDENT) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "A student account is required");
        }
        return account;
    }
}
