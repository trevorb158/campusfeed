package com.campusfeed.api.staff;

import com.campusfeed.api.auth.AuthService;
import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.UserAccountRepository;
import java.nio.charset.StandardCharsets;
import java.util.List;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class PasswordResetService {
    public record Account(Long id, String fullName, String identifier, AccountRole role) {
        static Account from(UserAccount user) {
            return new Account(user.getId(), user.getFullName(),
                    user.getRole() == AccountRole.STUDENT ? user.getRegistrationNumber() : user.getUsername(), user.getRole());
        }
    }

    private final AuthService auth;
    private final UserAccountRepository users;
    private final PasswordEncoder passwords;
    private final JdbcTemplate jdbc;

    public PasswordResetService(AuthService auth, UserAccountRepository users, PasswordEncoder passwords, JdbcTemplate jdbc) {
        this.auth = auth;
        this.users = users;
        this.passwords = passwords;
        this.jdbc = jdbc;
    }

    private void authorize(Long actorId) {
        UserAccount actor = auth.activeAccount(actorId);
        if (actor.getRole() != AccountRole.UNIT_ADMIN || !actor.canResetPasswords()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "ICT Unit password-reset permission required");
        }
    }

    @Transactional(readOnly = true)
    public List<Account> search(Long actorId, String query) {
        authorize(actorId);
        String term = query == null ? "" : query.trim();
        if (term.length() < 2 || term.length() > 100) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Enter 2–100 search characters");
        }
        return users.searchPasswordResetAccounts(term, PageRequest.of(0, 20, Sort.by("fullName", "id")))
                .getContent().stream().map(Account::from).toList();
    }

    @Transactional
    public void reset(Long actorId, Long targetId, String password) {
        authorize(actorId);
        if (password == null || password.length() < 8 || password.getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Password must be at least 8 characters and at most 72 bytes");
        }
        UserAccount target = users.lockForPasswordReset(targetId)
                .filter(UserAccount::isEnabled)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Account not found"));
        if (actorId.equals(targetId) || target.canResetPasswords() || target.canManageAccounts()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "ICT recovery accounts require administrator assistance");
        }
        target.resetPassword(passwords.encode(password));
        users.save(target);
        jdbc.update("INSERT INTO password_reset_audit (actor_id, target_id) VALUES (?, ?)", actorId, targetId);
    }
}
