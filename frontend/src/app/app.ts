import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { forkJoin } from 'rxjs';

interface Department {
  id: number;
  code: string;
  name: string;
}

type StudyCategory = 'VETA' | 'DIPLOMA' | 'DEGREE';
type Gender = 'FEMALE' | 'MALE' | 'OTHER';
type ResidenceStatus = 'HOSTEL' | 'NON_HOSTEL';
type View = 'home' | 'login' | 'register' | 'profile';

interface StudyLevel {
  code: string;
  displayName: string;
  category: StudyCategory;
}

interface Account {
  id: number;
  email: string;
  fullName: string;
  role: string;
}

interface StudentProfile {
  id: number;
  email: string;
  fullName: string;
  registrationNumber: string;
  departmentId: number;
  departmentCode: string;
  departmentName: string;
  levelCode: string;
  levelDisplayName: string;
  studyCategory: StudyCategory;
  gender: Gender;
  residence: ResidenceStatus;
  residenceIsStudentDeclared: boolean;
}

interface AuthTokenResponse {
  accessToken: string;
  tokenType: string;
  expiresIn: number;
  user: Account;
}

const API = 'http://localhost:8080/api';
const TOKEN_KEY = 'campusfeed.access-token';

@Component({
  selector: 'app-root',
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.css',
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);

  protected readonly view = signal<View>('home');
  protected readonly account = signal<Account | null>(null);
  protected readonly profile = signal<StudentProfile | null>(null);
  protected readonly departments = signal<Department[]>([]);
  protected readonly levels = signal<StudyLevel[]>([]);
  protected readonly loadingCatalog = signal(true);
  protected readonly catalogError = signal('');
  protected readonly busy = signal(false);
  protected readonly formError = signal('');
  protected readonly formMessage = signal('');

  protected loginModel = { email: '', password: '' };
  protected registrationModel = {
    email: '',
    password: '',
    fullName: '',
    registrationNumber: '',
    departmentId: null as number | null,
    levelCode: '',
    gender: 'FEMALE' as Gender,
    residence: 'HOSTEL' as ResidenceStatus,
  };
  protected profileModel = {
    fullName: '',
    departmentId: null as number | null,
    levelCode: '',
    gender: 'FEMALE' as Gender,
    residence: 'HOSTEL' as ResidenceStatus,
  };

  ngOnInit(): void {
    this.loadCatalog();
    if (this.readToken()) this.restoreSession();
  }

  protected levelsFor(category: StudyCategory): StudyLevel[] {
    return this.levels().filter((level) => level.category === category);
  }

  protected open(view: 'home' | 'login' | 'register'): void {
    this.clearFeedback();
    this.view.set(view);
  }

  protected loadCatalog(): void {
    this.loadingCatalog.set(true);
    this.catalogError.set('');
    forkJoin({
      departments: this.http.get<Department[]>(`${API}/meta/departments`),
      levels: this.http.get<StudyLevel[]>(`${API}/meta/levels`),
    }).subscribe({
      next: ({ departments, levels }) => {
        this.departments.set(departments);
        this.levels.set(levels);
        this.loadingCatalog.set(false);
      },
      error: () => {
        this.catalogError.set('Could not load the campus catalogue. Is the API running?');
        this.loadingCatalog.set(false);
      },
    });
  }

  protected signIn(): void {
    this.clearFeedback();
    this.busy.set(true);
    this.submitLogin(this.loginModel.email, this.loginModel.password);
  }

  protected register(): void {
    this.clearFeedback();
    this.busy.set(true);
    this.http.post<Account>(`${API}/auth/register`, {
      ...this.registrationModel,
      registrationNumber: this.registrationModel.registrationNumber.trim().toUpperCase(),
    }).subscribe({
      next: () => {
        this.submitLogin(this.registrationModel.email, this.registrationModel.password);
      },
      error: (error: HttpErrorResponse) => {
        this.busy.set(false);
        this.formError.set(this.messageFrom(error, 'Could not create your account. Check the details and try again.'));
      },
    });
  }

  protected updateProfile(): void {
    this.clearFeedback();
    this.busy.set(true);
    this.http.put<StudentProfile>(`${API}/students/me/profile`, {
      ...this.profileModel,
      fullName: this.profileModel.fullName.trim(),
    }).subscribe({
      next: (profile) => {
        this.profile.set(profile);
        this.profileModel = {
          fullName: profile.fullName,
          departmentId: profile.departmentId,
          levelCode: profile.levelCode,
          gender: profile.gender,
          residence: profile.residence,
        };
        this.formMessage.set('Profile saved. Your residence is student-declared.');
        this.busy.set(false);
      },
      error: (error: HttpErrorResponse) => {
        this.formError.set(this.messageFrom(error, 'Could not save your profile. Please try again.'));
        this.busy.set(false);
      },
    });
  }

  protected signOut(): void {
    if (typeof sessionStorage !== 'undefined') sessionStorage.removeItem(TOKEN_KEY);
    this.account.set(null);
    this.profile.set(null);
    this.view.set('home');
    this.clearFeedback();
  }

  private submitLogin(email: string, password: string): void {
    this.http.post<AuthTokenResponse>(`${API}/auth/login`, { email, password }).subscribe({
      next: (response) => {
        if (typeof sessionStorage !== 'undefined') sessionStorage.setItem(TOKEN_KEY, response.accessToken);
        this.account.set(response.user);
        this.fetchProfile();
      },
      error: (error: HttpErrorResponse) => {
        this.busy.set(false);
        this.formError.set(this.messageFrom(error, 'Sign in failed. Check your email and password.'));
      },
    });
  }

  private restoreSession(): void {
    this.http.get<Account>(`${API}/auth/me`).subscribe({
      next: (account) => {
        if (account.role !== 'STUDENT') {
          this.signOut();
          return;
        }
        this.account.set(account);
        this.fetchProfile();
      },
      error: () => this.signOut(),
    });
  }

  private fetchProfile(): void {
    this.http.get<StudentProfile>(`${API}/students/me/profile`).subscribe({
      next: (profile) => {
        this.profile.set(profile);
        this.profileModel = {
          fullName: profile.fullName,
          departmentId: profile.departmentId,
          levelCode: profile.levelCode,
          gender: profile.gender,
          residence: profile.residence,
        };
        this.view.set('profile');
        this.busy.set(false);
        this.clearFeedback();
      },
      error: (error: HttpErrorResponse) => {
        this.busy.set(false);
        if (error.status === 401) this.signOut();
        else this.formError.set(this.messageFrom(error, 'Could not load the student profile.'));
      },
    });
  }

  private readToken(): string | null {
    return typeof sessionStorage === 'undefined' ? null : sessionStorage.getItem(TOKEN_KEY);
  }

  private clearFeedback(): void {
    this.formError.set('');
    this.formMessage.set('');
  }

  private messageFrom(error: HttpErrorResponse, fallback: string): string {
    return error.error?.detail ?? error.error?.message ?? fallback;
  }
}
