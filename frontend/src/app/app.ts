import { API } from './api-path';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, effect, inject, signal, untracked } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { forkJoin } from 'rxjs';
import { StaffWorkspace } from './staff-workspace';
import { NoticeCard } from './notice-card';
import { NoticeDetail } from './notice-detail';
import { FeedItem } from './notice';
import { SessionExpiry } from './session-expiry';

interface Department {
  id: number;
  code: string;
  name: string;
}

type StudyCategory = 'VETA' | 'DIPLOMA' | 'DEGREE';
type Gender = 'FEMALE' | 'MALE';
type ResidenceStatus = 'HOSTEL' | 'NON_HOSTEL';
type LoanStatus = 'PRIVATE' | 'HESLB' | 'GOVERNMENT_SPONSORED';
type View = 'home' | 'login' | 'profile' | 'feed' | 'staff';
type FeedFilter = 'ALL' | 'RECENT' | 'NEWS' | 'ADVERT' | 'SAVED';

interface FeedPage { items: FeedItem[]; hasNext: boolean; }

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
  departmentId: number | null;
  departmentName: string | null;
  canResetPasswords: boolean;
  canManageAccounts: boolean;
}

interface StudentProfile {
  id: number;
  email: string | null;
  fullName: string;
  registrationNumber: string;
  departmentId: number;
  departmentCode: string;
  departmentName: string;
  levelCode: string;
  levelDisplayName: string;
  studyCategory: StudyCategory;
  gender: Gender | 'OTHER';
  residence: ResidenceStatus;
  loanStatus: LoanStatus | 'NO_LOAN' | 'OTHER_LOAN' | 'UNDISCLOSED';
  residenceIsStudentDeclared: boolean;
}

interface AuthTokenResponse {
  accessToken: string;
  tokenType: string;
  expiresIn: number;
  user: Account;
}

const TOKEN_KEY = 'campusfeed.access-token';

@Component({
  selector: 'app-root',
  imports: [FormsModule, StaffWorkspace, NoticeCard, NoticeDetail],
  templateUrl: './app.html',
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly sessionExpiry = inject(SessionExpiry);

  constructor() {
    // The interceptor flags a rejected token; return to sign-in with a clear explanation.
    effect(() => {
      if (!this.sessionExpiry.expired()) return;
      untracked(() => {
        this.sessionExpiry.expired.set(false);
        this.signOut();
        this.formError.set('Your session has expired. Please sign in again.');
      });
    });
  }

  protected readonly view = signal<View>('login');
  protected readonly account = signal<Account | null>(null);
  protected readonly profile = signal<StudentProfile | null>(null);
  protected readonly profileError = signal('');
  protected readonly departments = signal<Department[]>([]);
  protected readonly levels = signal<StudyLevel[]>([]);
  protected readonly loadingCatalog = signal(true);
  protected readonly catalogError = signal('');
  protected readonly busy = signal(false);
  protected readonly formError = signal('');
  protected readonly formMessage = signal('');
  protected readonly feedItems = signal<FeedItem[]>([]);
  protected readonly feedLoading = signal(false);
  protected readonly feedError = signal('');
  protected readonly feedHasNext = signal(false);
  protected readonly filter = signal<FeedFilter>('ALL');
  protected readonly filters: { id: FeedFilter; label: string }[] = [
    { id: 'ALL', label: 'All' }, { id: 'RECENT', label: 'Recent' },
    { id: 'NEWS', label: 'Announcements' }, { id: 'ADVERT', label: 'Adverts' },
  ];
  protected readonly selectedNotice = signal<FeedItem | null>(null);
  protected readonly search = signal('');
  protected readonly savedIds = signal<number[]>([]);
  protected readonly showPassword = signal(false);
  protected readonly noticeMessage = signal('');
  private feedPage = 0;

  protected filteredItems(): FeedItem[] {
    const query = this.search().trim().toLowerCase();
    const filter = this.filter();
    return this.feedItems().filter(item =>
      (filter === 'ALL' || (filter === 'SAVED' ? this.savedIds().includes(item.id)
        : filter === 'RECENT' ? new Date(item.publishedAt).getTime() >= Date.now() - 7 * 24 * 60 * 60 * 1000
        : item.type === filter)) &&
      (!query || `${item.title} ${item.body} ${item.publisher}`.toLowerCase().includes(query)));
  }

  protected upcomingNotices(): FeedItem[] {
    return this.feedItems().filter(item => item.expiresAt && new Date(item.expiresAt).getTime() > Date.now())
      .sort((a, b) => new Date(a.expiresAt!).getTime() - new Date(b.expiresAt!).getTime()).slice(0, 3);
  }

  protected openFeed(filter: FeedFilter = 'ALL'): void {
    this.clearFeedback();
    this.filter.set(filter);
    this.search.set('');
    this.view.set('feed');
    window.scrollTo({ top: 0, behavior: 'instant' });
    if (!this.feedLoading()) this.loadFeed();
  }

  protected loadFeed(more = false): void {
    if (this.feedLoading()) return;
    this.feedLoading.set(true);
    this.feedError.set('');
    const page = more ? this.feedPage + 1 : 0;
    this.http.get<FeedPage>(`${API}/students/me/feed?page=${page}`).subscribe({
      next: result => {
        this.feedItems.set(more ? [...this.feedItems(), ...result.items] : result.items);
        this.feedPage = page;
        this.feedHasNext.set(result.hasNext);
        this.feedLoading.set(false);
      },
      error: (error: HttpErrorResponse) => {
        this.feedLoading.set(false);
        if (error.status === 401 || error.status === 403) { this.signOut(); return; }
        this.feedError.set('Could not load your feed. Check the connection and try again.');
      },
    });
  }

  protected toggleSaved(id: number): void {
    const ids = this.savedIds().includes(id) ? this.savedIds().filter(value => value !== id) : [...this.savedIds(), id];
    this.savedIds.set(ids);
    if (this.account()) localStorage.setItem(`campusfeed.saved.${this.account()!.id}`, JSON.stringify(ids));
  }

  protected async shareNotice(item: FeedItem): Promise<void> {
    try {
      await navigator.clipboard.writeText(`${item.title}\n${item.body}`);
      this.noticeMessage.set('Announcement copied to clipboard.');
    } catch {
      this.noticeMessage.set('Could not copy the announcement. Please check browser clipboard permissions.');
    }
  }

  protected formatDate(value: string): string {
    return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value));
  }

  protected initials(name: string): string {
    return name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join('').toUpperCase();
  }

  protected viewProfile(): void {
    this.clearFeedback();
    this.view.set('profile');
    this.profileError.set('');
    this.http.get<StudentProfile>(`${API}/students/me/profile`).subscribe({
      next: profile => this.profile.set(profile),
      error: () => this.profileError.set('Could not refresh your profile. Please try again.'),
    });
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  protected returnToAccount(): void {
    if (this.account()?.role === 'STUDENT') { this.openFeed(); return; }
    if (this.account()) {
      this.view.set('staff');
      window.scrollTo({ top: 0, behavior: 'instant' });
    } else this.open('login');
  }

  private enterAccount(account: Account): void {
    this.account.set(account);
    this.loginModel.password = '';
    if (account.role === 'STUDENT') {
      this.fetchProfile();
    } else {
      if (!window.location.hash.startsWith('#/staff/')) {
        window.history.replaceState(null, '', '#/staff/new');
      }
      this.view.set('staff');
      this.busy.set(false);
      this.clearFeedback();
      window.scrollTo({ top: 0, behavior: 'instant' });
    }
  }

  protected loginModel = { identifier: '', password: '' };
  ngOnInit(): void {
    this.loadCatalog();
    if (this.readToken()) this.restoreSession();
  }

  protected levelsFor(category: StudyCategory): StudyLevel[] {
    return this.levels().filter((level) => level.category === category);
  }

  protected open(view: 'home' | 'login'): void {
    this.clearFeedback();
    this.view.set(view);
    window.scrollTo({ top: 0, behavior: 'instant' });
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
    this.submitLogin(this.loginModel.identifier, this.loginModel.password);
  }

  protected signOut(): void {
    if (typeof sessionStorage !== 'undefined') sessionStorage.removeItem(TOKEN_KEY);
    this.account.set(null);
    this.profile.set(null);
    this.feedItems.set([]);
    this.savedIds.set([]);
    this.noticeMessage.set('');
    this.view.set('login');
    window.history.replaceState(null, '', '#auth');
    this.clearFeedback();
  }

  private submitLogin(identifier: string, password: string): void {
    this.http.post<AuthTokenResponse>(`${API}/auth/login`, { identifier, password }).subscribe({
      next: (response) => {
        if (typeof sessionStorage !== 'undefined') sessionStorage.setItem(TOKEN_KEY, response.accessToken);
        this.enterAccount(response.user);
      },
      error: (error: HttpErrorResponse) => {
        this.busy.set(false);
        this.formError.set(this.messageFrom(error, 'Sign in failed. Check your sign-in details.'));
      },
    });
  }

  private restoreSession(): void {
    this.http.get<Account>(`${API}/auth/me`).subscribe({
      next: (account) => {
        this.enterAccount(account);
      },
      error: () => this.signOut(),
    });
  }

  private fetchProfile(): void {
    this.http.get<StudentProfile>(`${API}/students/me/profile`).subscribe({
      next: (profile) => {
        this.profile.set(profile);
        window.history.replaceState(null, '', '#feed');
        this.feedItems.set([]);
        try {
          const saved = JSON.parse(localStorage.getItem(`campusfeed.saved.${profile.id}`) ?? '[]');
          this.savedIds.set(Array.isArray(saved) ? saved.filter((id): id is number => typeof id === 'number') : []);
        } catch { this.savedIds.set([]); }
        this.openFeed();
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
