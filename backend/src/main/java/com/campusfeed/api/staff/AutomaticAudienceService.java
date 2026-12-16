package com.campusfeed.api.staff;

import com.campusfeed.api.domain.*;
import com.campusfeed.api.repository.DepartmentRepository;
import com.campusfeed.api.repository.StudyLevelRepository;
import java.util.Map;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

@Service
public class AutomaticAudienceService {
    public record RouteResponse(boolean ready, Boolean allStudents, Map<String, String> audience, String reason) {}
    public record Selection(Department department, StudyLevel level, StudyCategory category, Gender gender,
                            ResidenceStatus residence, LoanStatus loanStatus) {}

    private final RestClient client;
    private final DepartmentRepository departments;
    private final StudyLevelRepository levels;
    private final tools.jackson.databind.ObjectMapper mapper;

    public AutomaticAudienceService(DepartmentRepository departments, StudyLevelRepository levels,
                                    tools.jackson.databind.ObjectMapper mapper,
                                    @Value("${campusfeed.ml.url}") String url) {
        this.departments = departments;
        this.levels = levels;
        this.mapper = mapper;
        var factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(2000);
        factory.setReadTimeout(5000);
        this.client = RestClient.builder().baseUrl(url).requestFactory(factory).build();
    }

    public Selection resolve(String title, String body) {
        RouteResponse result;
        try {
            byte[] json = mapper.writeValueAsBytes(Map.of("title", title, "body", body));
            result = client.post().uri("/route").contentType(org.springframework.http.MediaType.APPLICATION_JSON)
                    .contentLength(json.length).body(json)
                    .retrieve().body(RouteResponse.class);
        } catch (RestClientException ex) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE,
                    "Automatic audience service is unavailable. Your draft can be published after manual review.");
        }
        if (result == null || !result.ready()) {
            String reason = result == null ? null : result.reason();
            throw new ResponseStatusException(HttpStatus.CONFLICT, reason == null || reason.length() > 200
                    ? "The audience needs manual review." : reason);
        }
        Map<String, String> values = result.audience();
        if (values == null || (values.isEmpty() && !Boolean.TRUE.equals(result.allStudents()))
                || !Set.of("department", "studyTarget", "gender", "residence", "loanStatus").containsAll(values.keySet())) {
            throw invalidRoute();
        }
        try {
            Department department = null;
            if (values.containsKey("department")) {
                String code = values.get("department");
                department = departments.findAll().stream().filter(d -> d.getCode().equals(code)).findFirst()
                        .orElseThrow(AutomaticAudienceService::invalidRoute);
            }
            StudyLevel level = null;
            StudyCategory category = null;
            if (values.containsKey("studyTarget")) {
                String target = values.get("studyTarget");
                if (target.startsWith("level:")) {
                    level = levels.findByCode(target.substring(6)).orElseThrow(AutomaticAudienceService::invalidRoute);
                } else if (target.startsWith("category:")) {
                    category = StudyCategory.valueOf(target.substring(9));
                } else throw invalidRoute();
            }
            Gender gender = values.containsKey("gender") ? Gender.valueOf(values.get("gender")) : null;
            ResidenceStatus residence = values.containsKey("residence") ? ResidenceStatus.valueOf(values.get("residence")) : null;
            LoanStatus loan = values.containsKey("loanStatus") ? LoanStatus.valueOf(values.get("loanStatus")) : null;
            if (gender == Gender.OTHER || (loan != null && !loan.selectable())) throw invalidRoute();
            return new Selection(department, level, category, gender, residence, loan);
        } catch (IllegalArgumentException | NullPointerException ex) {
            throw invalidRoute();
        }
    }

    private static ResponseStatusException invalidRoute() {
        return new ResponseStatusException(HttpStatus.CONFLICT, "The suggested audience needs manual review.");
    }
}
