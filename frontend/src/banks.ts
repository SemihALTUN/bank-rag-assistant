// Banks and regulators covered by the indexed documents (data/raw).
export interface BankInfo {
  name: string;
  color: string;
  docs: number;
}

export const BANKS: Record<string, BankInfo> = {
  akbank: { name: "Akbank", color: "#c0645a", docs: 2 },
  garanti: { name: "Garanti BBVA", color: "#5f8f6e", docs: 3 },
  isbank: { name: "İş Bankası", color: "#5b7fa6", docs: 3 },
  ziraat: { name: "Ziraat Bankası", color: "#c48a4e", docs: 3 },
  bddk: { name: "BDDK", color: "#8a7aa8", docs: 3 },
};

export const TOTAL_DOCS = Object.values(BANKS).reduce((sum, b) => sum + b.docs, 0);

export function bankOf(key: string): BankInfo {
  return BANKS[key] ?? { name: key, color: "#a39a8c", docs: 0 };
}
