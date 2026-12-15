package com.campusfeed.api.auth;

import com.campusfeed.api.domain.Department;
import com.campusfeed.api.domain.Gender;
import com.campusfeed.api.domain.ResidenceStatus;
import com.campusfeed.api.domain.StudyLevel;
import com.campusfeed.api.domain.UserAccount;
import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.time.Duration;
import java.time.Instant;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class AuthService {

    private final UserAccountRepository userAccountRepository;
    private final DepartmentRepository departmentRepository;
    private final StudyLevelRepository studyLevelRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtEncoder jwtEncoder;
    private final String issuer;
    private final Duration tokenLifetime;

    public AuthService(
            UserAccountRepository userAccountRepository,
            DepartmentRepository departmentRepository,
            StudyLevelRepository studyLevelRepository,
            PasswordEncoder passwordEncoder,
            JwtEncoder jwtEncoder,
            @Value("${campusfeed.jwt.issuer}") String issuer,
            @Value("${campusfeed.jwt.access-token-minutes}") long tokenLifetimeMinutes) {
        this.userAccountRepository = userAccountRepository;
        this.departmentRepository = departmentRepository;
        this.studyLevelRepository = studyLevelRepository;
        this.passwordEncoder = passwordEncoder;
        this.jwtEncoder = jwtEncoder;
        this.issuer = issuer;
        this.tokenLifetime = Duration.ofMinutes(tokenLifetimeMinutes);
    }

    @Transactional
    public AccountResponse registerStudent(RegistrationRequest request) {
        if (request.password().getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Password is too long when encoded");
        }
        com.campusfeed.api.domain.AudienceChoices.validate(request.gender(), request.loanStatus(), true);
        String email = normalizeEmail(request.email());
        String registrationNumber = request.registrationNumber().trim().toUpperCase(Locale.ROOT);
        if (userAccountRepository.existsByEmail(email)) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "An account with this email already exists");
        }
        if (userAccountRepository.existsByRegistrationNumber(registrationNumber)) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "This registration number is already in use");
        }

        Department department = departmentRepository.findById(request.departmentId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown department"));
        StudyLevel level = studyLevelRepository.findByCode(request.levelCode().trim().toUpperCase(Locale.ROOT))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown study level"));
        UserAccount student = UserAccount.registerStudent(
                email,
                passwordEncoder.encode(request.password()),
                request.fullName().trim(),
                registrationNumber,
                department,
                level,
                request.gender(),
                request.residence(), request.loanStatus());
        try {
            return AccountResponse.from(userAccountRepository.save(student));
        } catch (DataIntegrityViolationException exception) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "The email or registration number is already in use");
        }
    }

    @Transactional(readOnly = true)
    public AuthTokenResponse login(LoginRequest request) {
        if (request.password().getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid email or password");
        }
        String email = normalizeEmail(request.email());
        UserAccount account = userAccountRepository.findByEmail(email)
                .filter(UserAccount::isEnabled)
                .filter(user -> passwordEncoder.matches(request.password(), user.getPasswordHash()))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid email or password"));

        Instant issuedAt = Instant.now();
        Instant expiresAt = issuedAt.plus(tokenLifetime);
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(issuer)
                .subject(account.getId().toString())
                .issuedAt(issuedAt)
                .expiresAt(expiresAt)
                .claim("roles", List.of("ROLE_" + account.getRole().name()))
                .build();
        JwsHeader header = JwsHeader.with(MacAlgorithm.HS256).build();
        String token = jwtEncoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
        return new AuthTokenResponse(token, "Bearer", tokenLifetime.toSeconds(), AccountResponse.from(account));
    }

    @Transactional(readOnly = true)
    public AccountResponse currentAccount(Long accountId) {
        return AccountResponse.from(activeAccount(accountId));
    }

    @Transactional(readOnly = true)
    public UserAccount activeAccount(Long accountId) {
        return userAccountRepository.findByIdAndEnabledTrue(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account is unavailable"));
    }

    private static final java.util.Set<String> SEED_ALIASES = java.util.Set.of(
            "ict.l4.hostel@campusfeed.test", "ict.l4.outside@campusfeed.test",
            "ict.l5.hostel@campusfeed.test", "business.l4.hostel@campusfeed.test",
            "ict.degree@campusfeed.test", "electrical.veta@campusfeed.test",
            "ict.staff@campusfeed.test", "unit.staff@campusfeed.test", "super.admin@campusfeed.test");

    private String normalizeEmail(String email) {
        String normalized = email.trim().toLowerCase(Locale.ROOT);
        if (normalized.startsWith("demo.") && SEED_ALIASES.contains(normalized.substring(5))) {
            return normalized.substring(5);
        }
        return normalized;
    }
}
