import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { API } from './api-path';

interface ResetAccount { id: number; fullName: string; identifier: string; role: string; }

@Component({
  selector: 'app-password-resets',
  imports: [FormsModule],
  templateUrl: './password-resets.html',
  styleUrl: './password-resets.css',
})
export class PasswordResets {
  private readonly http = inject(HttpClient);
  protected readonly results = signal<ResetAccount[]>([]);
  protected readonly selected = signal<ResetAccount | null>(null);
  protected readonly busy = signal(false);
  protected readonly searched = signal(false);
  protected readonly error = signal('');
  protected readonly message = signal('');
  protected query = '';
  protected password = '';
  protected confirmation = '';

  protected search(): void {
    if (this.busy() || this.query.trim().length < 2) return;
    this.selected.set(null); this.clearPasswords(); this.error.set(''); this.message.set('');
    this.busy.set(true); this.searched.set(false); this.results.set([]);
    this.http.get<ResetAccount[]>(`${API}/staff/password-resets/accounts`, { params: { query: this.query.trim() } }).subscribe({
      next: accounts => { this.results.set(accounts); this.searched.set(true); this.busy.set(false); },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.error.set(error.error?.detail ?? 'Account search failed.'); },
    });
  }

  protected choose(account: ResetAccount): void {
    this.selected.set(account); this.clearPasswords(); this.error.set(''); this.message.set('');
  }

  protected cancel(): void { this.selected.set(null); this.clearPasswords(); this.error.set(''); }

  protected reset(): void {
    const account = this.selected();
    if (!account || this.busy()) return;
    this.error.set(''); this.message.set('');
    if (this.password !== this.confirmation) { this.error.set('Passwords do not match.'); return; }
    this.busy.set(true);
    this.http.post(`${API}/staff/password-resets/accounts/${account.id}`, { password: this.password }).subscribe({
      next: () => {
        this.busy.set(false); this.cancel(); this.results.set([]); this.searched.set(false); this.query = '';
        this.message.set(`Password reset for ${account.identifier}. Existing sessions have been signed out.`);
      },
      error: (error: HttpErrorResponse) => { this.busy.set(false); this.clearPasswords(); this.error.set(error.error?.detail ?? 'Password reset failed.'); },
    });
  }

  private clearPasswords(): void { this.password = ''; this.confirmation = ''; }
}
