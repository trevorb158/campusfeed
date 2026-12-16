package com.campusfeed.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

@Entity
@Table(name = "users")
public class UserAccount {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, length = 254)
    private String email;

    @Column(name = "password_hash", nullable = false, length = 100)
    private String passwordHash;

    @Column(name = "full_name", nullable = false, length = 120)
    private String fullName;

    @Column(name = "office_name", length = 120)
    private String officeName;

    @Column(length = 80, unique = true)
    private String username;

    @Column(name = "profile_reviewed", nullable = false)
    private boolean profileReviewed;

    @Column(name = "can_reset_passwords", nullable = false)
    private boolean canResetPasswords;

    @Column(name = "can_manage_accounts", nullable = false)
    private boolean canManageAccounts;

    @Column(name = "credential_version", nullable = false)
    private long credentialVersion;

    @Column(name = "registration_number", unique = true, length = 40)
    private String registrationNumber;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private AccountRole role;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "department_id")
    private Department department;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "level_id")
    private StudyLevel level;

    @Enumerated(EnumType.STRING)
    @Column(length = 12)
    private Gender gender;

    @Enumerated(EnumType.STRING)
    @Column(length = 20)
    private ResidenceStatus residence;

    @Enumerated(EnumType.STRING)
    @Column(name = "loan_status", nullable = false, length = 24)
    private LoanStatus loanStatus = LoanStatus.UNDISCLOSED;

    @Column(nullable = false)
    private boolean enabled = true;

    protected UserAccount() {
    }

    public static UserAccount registerStudent(
            String email,
            String passwordHash,
            String fullName,
            String registrationNumber,
            Department department,
            StudyLevel level,
            Gender gender,
            ResidenceStatus residence, LoanStatus loanStatus) {
        UserAccount account = new UserAccount();
        account.email = email;
        account.passwordHash = passwordHash;
        account.fullName = fullName;
        account.registrationNumber = registrationNumber;
        account.role = AccountRole.STUDENT;
        account.updateStudentProfile(fullName, department, level, gender, residence, loanStatus);
        return account;
    }

    public void updateStudentProfile(
            String fullName,
            Department department,
            StudyLevel level,
            Gender gender,
            ResidenceStatus residence, LoanStatus loanStatus) {
        if (role != AccountRole.STUDENT) {
            throw new IllegalStateException("Only student accounts have student profiles");
        }
        this.fullName = fullName;
        this.department = department;
        this.level = level;
        this.gender = gender;
        this.residence = residence;
        this.loanStatus = loanStatus == null ? LoanStatus.UNDISCLOSED : loanStatus;
    }

    public void reviewStudentProfile(String email, String registrationNumber, String fullName,
                                     Department department, StudyLevel level, Gender gender,
                                     ResidenceStatus residence, LoanStatus loanStatus) {
        updateStudentProfile(fullName, department, level, gender, residence, loanStatus);
        this.email = email;
        this.registrationNumber = registrationNumber;
        this.profileReviewed = true;
    }

    public Long getId() { return id; }
    public String getEmail() { return email; }
    public String getPasswordHash() { return passwordHash; }
    public String getFullName() { return fullName; }
    public String getOfficeName() { return officeName; }
    public String getUsername() { return username; }
    public boolean isProfileReviewed() { return profileReviewed; }
    public boolean canResetPasswords() { return canResetPasswords; }
    public boolean canManageAccounts() { return canManageAccounts; }
    public static UserAccount registerStaff(String email, String username, String passwordHash, String fullName,
                                            String officeName, AccountRole role, Department department) {
        if (role == AccountRole.STUDENT) throw new IllegalArgumentException("Staff role required");
        UserAccount account = new UserAccount();
        account.passwordHash = passwordHash;
        account.role = role;
        account.updateStaff(email, username, fullName, officeName, department, true);
        return account;
    }
    public void updateStaff(String email, String username, String fullName, String officeName,
                            Department department, boolean enabled) {
        if (role == AccountRole.STUDENT) throw new IllegalStateException("Staff account required");
        this.email = email;
        this.username = username;
        this.fullName = fullName;
        this.officeName = officeName;
        this.department = department;
        this.enabled = enabled;
    }
    public void setAccountEnabled(boolean enabled) { this.enabled = enabled; }
    public void invalidateSessions() { this.credentialVersion++; }
    public long getCredentialVersion() { return credentialVersion; }
    public void resetPassword(String encodedPassword) {
        this.passwordHash = encodedPassword;
        this.credentialVersion++;
    }
    public String getRegistrationNumber() { return registrationNumber; }
    public AccountRole getRole() { return role; }
    public Department getDepartment() { return department; }
    public StudyLevel getLevel() { return level; }
    public Gender getGender() { return gender; }
    public LoanStatus getLoanStatus() { return loanStatus; }
    public ResidenceStatus getResidence() { return residence; }
    public boolean isEnabled() { return enabled; }
}
