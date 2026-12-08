package com.campusfeed.api.meta;

import com.campusfeed.api.domain.StudyLevel;
import com.campusfeed.api.domain.StudyCategory;

public record StudyLevelResponse(String code, String displayName, StudyCategory category) {
    static StudyLevelResponse from(StudyLevel level) {
        return new StudyLevelResponse(level.getCode(), level.getDisplayName(), level.getCategory());
    }
}
