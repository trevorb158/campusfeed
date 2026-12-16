import { Injectable, signal } from '@angular/core';

/** Set by the HTTP interceptor when the API rejects the signed-in user's token. */
@Injectable({ providedIn: 'root' })
export class SessionExpiry {
  readonly expired = signal(false);
}
