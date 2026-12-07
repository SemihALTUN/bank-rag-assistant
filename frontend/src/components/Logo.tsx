// "Konuşan B": the B of BankRAG whose lower bowl is an answer bubble.
const PATH =
  "M48 28H136A46 46 0 0 1 170 106A50 50 0 0 1 166 205L199 238L134 210H48ZM76 52V104H132A26 26 0 0 0 132 52ZM76 128V186H144A29 29 0 0 0 144 128Z";

export function LogoMark({ size = 24 }: { size?: number }) {
  return (
    <svg className="logo-mark" viewBox="0 0 256 256" width={size} height={size} aria-hidden="true">
      <path fill="currentColor" fillRule="evenodd" d={PATH} />
    </svg>
  );
}

export function LogoTile({ size = 40 }: { size?: number }) {
  return (
    <span className="logo-tile" style={{ width: size, height: size, borderRadius: size * 0.3 }}>
      <LogoMark size={Math.round(size * 0.64)} />
    </span>
  );
}
