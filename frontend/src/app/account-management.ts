import { Component, OnInit, inject, input, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { API } from './api-path';

interface Department { id: number; name: string; }
interface Level { code: string; displayName: string; }
interface ManagedAccount {
  id: number; fullName: string; email: string | null; role: string; username: string | null;
  registrationNumber: string | null; officeName: string | null; departmentId: number | null;
  levelCode: string | null; gender: string | null; residence: string | null; loanStatus: string | null;
  enabled: boolean; protectedAccount: boolean;
}
interface AccountPage { items: ManagedAccount[]; page: number; totalPages: number; }

@Component({
  selector: 'app-account-management',
  imports: [FormsModule],
  templateUrl: './account-management.html',
  styleUrl: './account-management.css',
})
export class AccountManagement implements OnInit {
  readonly departments = input.required<Department[]>();
  readonly levels = input.required<Level[]>();
  private readonly http = inject(HttpClient);
  private readonly api = `${API}/staff/accounts`;
  protected readonly accounts = signal<ManagedAccount[]>([]);
  protected readonly page = signal(0);
  protected readonly totalPages = signal(0);
  protected readonly editing = signal<number | null>(null);
  protected readonly showForm = signal(false);
  protected readonly busy = signal(false);
  protected readonly error = signal('');
  protected readonly message = signal('');
  protected query = '';
  private appliedQuery = '';
  protected form = this.emptyForm();

  ngOnInit(): void { this.load(0); }

  protected load(page: number): void {
    this.busy.set(true); this.error.set('');
    this.http.get<AccountPage>(this.api, { params: { page, query: this.appliedQuery } }).subscribe({
      next: result => { this.accounts.set(result.items); this.page.set(result.page); this.totalPages.set(result.totalPages); this.busy.set(false); },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(error.error?.detail ?? 'Could not load accounts.'); },
    });
  }

  protected search(): void { this.appliedQuery = this.query.trim(); this.load(0); }
  protected create(): void {
    this.form = this.emptyForm(); this.editing.set(null); this.showForm.set(true); this.error.set(''); this.message.set('');
  }
  protected edit(account: ManagedAccount): void {
    this.form = {
      fullName: account.fullName, email: account.email ?? '', role: account.role, username: account.username ?? '',
      registrationNumber: account.registrationNumber ?? '', officeName: account.officeName ?? '', departmentId: account.departmentId,
      levelCode: account.levelCode ?? '', gender: account.gender === 'OTHER' ? '' : account.gender ?? '',
      residence: account.residence ?? '', loanStatus: ['PRIVATE', 'HESLB', 'GOVERNMENT_SPONSORED'].includes(account.loanStatus ?? '') ? account.loanStatus! : '',
      enabled: account.enabled, initialPassword: '',
    };
    this.editing.set(account.id); this.showForm.set(true); this.error.set(''); this.message.set('');
  }
  protected cancel(): void { this.showForm.set(false); this.editing.set(null); this.form = this.emptyForm(); this.error.set(''); }
  protected save(): void {
    if (this.busy()) return;
    const id = this.editing();
    const { initialPassword, ...details } = this.form;
    const payload = id === null ? { ...details, initialPassword } : details;
    this.busy.set(true); this.error.set(''); this.message.set('');
    const request = id === null ? this.http.post<ManagedAccount>(this.api, payload) : this.http.put<ManagedAccount>(`${this.api}/${id}`, payload);
    request.subscribe({
      next: () => { this.busy.set(false); this.cancel(); this.message.set('Account saved.'); this.load(0); },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(error.error?.detail ?? 'Could not save the account.'); },
    });
  }
  private emptyForm() {
    return { fullName: '', email: '', role: 'STUDENT', username: '', registrationNumber: '', officeName: '', departmentId: null as number | null,
      levelCode: '', gender: '', residence: 'HOSTEL', loanStatus: '', enabled: true, initialPassword: '' };
  }
}
