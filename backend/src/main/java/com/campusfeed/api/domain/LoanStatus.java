package com.campusfeed.api.domain;

public enum LoanStatus {
    HESLB, PRIVATE, GOVERNMENT_SPONSORED,
    // Read existing records without guessing how they map to the new categories.
    NO_LOAN, OTHER_LOAN, UNDISCLOSED;

    public boolean selectable() {
        return this == HESLB || this == PRIVATE || this == GOVERNMENT_SPONSORED;
    }
}
