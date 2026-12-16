export interface FeedItem {
  id: number;
  title: string;
  body: string;
  type: 'NEWS' | 'ADVERT';
  publisher: string;
  office: string;
  publishedAt: string;
  expiresAt: string | null;
  audience: string;
  photoPresent: boolean;
}
