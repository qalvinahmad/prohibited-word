export type Detector = 'profanity' | 'pii' | 'scam' | 'sensitive';
export type Action = 'block' | 'review' | 'help';

export interface ValidateOptions {
  /** Full locale such as `en-US`; sets both language and region. */
  locale?: string;
  /** Restrict to one or more language codes. Overrides `locale`. */
  lang?: string | string[];
  /** Region code such as `AU`. Overrides `locale`. */
  region?: string;
  categories?: string[];
  /** 1 to 3. Default 1. */
  minSeverity?: number;
  /** 0 to 1. Default 0. */
  minConfidence?: number;
  /** Default `['profanity']`. */
  detectors?: Detector[];
  /** Restrict to specific types inside the active detectors, e.g. `['phone']`. */
  types?: string[];
  customWords?: string[];
  whitelist?: string[];
}

export interface Match {
  word: string;
  category: string;
  severity: number;
  via: string;
  confidence: number;
  detector: Detector | 'culture';
  type: string;
  action: Action;
  /** First literal occurrence of `word`, or -1 when it was matched through leet or separators. */
  index: number;
}

export interface ValidationResult {
  isValid: boolean;
  needsReview: boolean;
  needsHelp: boolean;
  maxSeverity: number;
  found: Match[];
}

export interface DatasetInfo {
  version: number;
  released?: string;
  langs: number;
}

export interface Dataset {
  version: number;
  meta?: Record<string, unknown>;
  langs: Record<string, unknown>;
  [key: string]: unknown;
}

export function validate(text: string | null | undefined, opts?: ValidateOptions): ValidationResult;
export function contains(text: string | null | undefined, opts?: ValidateOptions): boolean;
export function censor(text: string | null | undefined, mask?: string, opts?: ValidateOptions): string;
export function normalize(text: string | null | undefined): string;
export function deobfuscate(text: string | null | undefined): string;
export function emojiKey(emoji: string): string;
export function entryPattern(word: string): string;
export function displayForm(word: string): string;
export function parseLocale(locale?: string | null): { lang?: string; region?: string };
export function datasetInfo(): DatasetInfo;
export function loadDataset(db: Dataset): void;
export function fetchDataset(url: string): Promise<Dataset>;
export function checkForUpdates(url: string): Promise<{
  current: DatasetInfo;
  remote: DatasetInfo;
  updateAvailable: boolean;
  remoteDb: Dataset;
}>;
