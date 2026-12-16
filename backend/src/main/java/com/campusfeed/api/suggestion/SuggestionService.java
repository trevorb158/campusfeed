package com.campusfeed.api.suggestion;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.Department;
import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

@Service
public class SuggestionService {
    public record Prediction(String value, Double confidence, String evidence, String note) {}
    public record Response(Prediction department, Prediction studyTarget, Prediction residence, Prediction loanStatus) {}
    public record DepartmentSuggestion(Long id, String code, Double confidence, String evidence) {}
    public record Result(DepartmentSuggestion department, Prediction studyTarget, Prediction residence,
                         Prediction loanStatus, List<String> notes) {}

    private static final org.slf4j.Logger log = org.slf4j.LoggerFactory.getLogger(SuggestionService.class);
    private final UserAccountRepository users;
    private final DepartmentRepository departments;
    private final StudyLevelRepository levels;
    private final RestClient client;
    private final tools.jackson.databind.ObjectMapper mapper;

    public SuggestionService(UserAccountRepository users, DepartmentRepository departments,
                             StudyLevelRepository levels, tools.jackson.databind.ObjectMapper mapper, @Value("${campusfeed.ml.url}") String url) {
        this.users = users;
        this.departments = departments;
        this.levels = levels;
        this.mapper = mapper;
        var factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(2000);
        factory.setReadTimeout(5000);
        this.client = RestClient.builder().baseUrl(url).requestFactory(factory).build();
    }

    @Transactional(readOnly = true)
    public Result suggest(Long accountId, SuggestionController.Request request) {
        var account = users.findByIdAndEnabledTrue(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account unavailable"));
        if (account.getRole() == AccountRole.STUDENT) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Staff access required");
        }
        // Resolve scope while the persistence session is open.
        Long allowedDepartment = account.getRole() == AccountRole.DEPT_ADMIN && account.getDepartment() != null
                ? account.getDepartment().getId() : null;
        if (account.getRole() == AccountRole.DEPT_ADMIN && allowedDepartment == null) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Department assignment required");
        }
        Response prediction;
        try {
            byte[] json = mapper.writeValueAsBytes(request);
            prediction = client.post().uri("/predict").contentType(org.springframework.http.MediaType.APPLICATION_JSON)
                    .contentLength(json.length).body(json).retrieve().body(Response.class);
        } catch (RestClientException ex) {
            log.warn("Neural service request failed: {}", ex.getClass().getSimpleName());
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                    "The suggestion service is unavailable. You can still select the audience manually.");
        }
        if (prediction == null) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "Empty suggestion response");
        }
        DepartmentSuggestion department = null;
        Prediction dep = prediction.department();
        if (valid(dep)) {
            var match = departments.findAll().stream()
                    .filter(d -> d.getCode().equals(dep.value()))
                    .filter(d -> allowedDepartment == null || d.getId().equals(allowedDepartment))
                    .findFirst();
            if (match.isPresent()) {
                Department d = match.get();
                department = new DepartmentSuggestion(d.getId(), d.getCode(), dep.confidence(), dep.evidence());
            }
        }
        Prediction study = prediction.studyTarget();
        if (valid(study)) {
            String value = study.value();
            boolean knownCategory = Set.of("category:VETA", "category:DIPLOMA", "category:DEGREE").contains(value);
            boolean knownLevel = value.startsWith("level:") && levels.findByCode(value.substring(6)).isPresent();
            if (!knownCategory && !knownLevel) study = null;
        } else study = null;
        Prediction residence = prediction.residence();
        if (!valid(residence) || !Set.of("HOSTEL", "NON_HOSTEL").contains(residence.value())) residence = null;
        Prediction loan = prediction.loanStatus();
        if (!valid(loan) || !Set.of("HESLB", "PRIVATE", "GOVERNMENT_SPONSORED").contains(loan.value())
                || loan.confidence() < 0.7) loan = null;
        List<String> notes = new ArrayList<>();
        addNote(notes, prediction.department());
        addNote(notes, prediction.studyTarget());
        addNote(notes, prediction.residence());
        addNote(notes, prediction.loanStatus());
        return new Result(department, study, residence, loan, notes);
    }

    private void addNote(List<String> notes, Prediction prediction) {
        if (prediction != null && prediction.value() == null && prediction.note() != null
                && !prediction.note().isBlank() && prediction.note().length() <= 200) {
            notes.add(prediction.note());
        }
    }

    private boolean valid(Prediction prediction) {
        return prediction != null && prediction.value() != null && prediction.confidence() != null
                && Double.isFinite(prediction.confidence()) && prediction.confidence() >= 0.65
                && prediction.confidence() <= 1;
    }
}
