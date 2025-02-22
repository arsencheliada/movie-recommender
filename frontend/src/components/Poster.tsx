type Props = { title: string; size?: "large" | "small" };

// Deterministic gradient per title, so the app needs no external poster images.
const hue = (text: string) => [...text].reduce((sum, char) => sum + char.charCodeAt(0), 0) % 360;

export const Poster = ({ title, size = "small" }: Props) => {
  const h = hue(title);
  const initials = title
    .split(/\s+/)
    .filter((word) => /^[A-Za-zÀ-ÿ]/.test(word))
    .slice(0, 2)
    .map((word) => word[0])
    .join("");
  return (
    <div
      className={`poster ${size}`}
      style={{ background: `linear-gradient(135deg, hsl(${h} 70% 45%), hsl(${(h + 60) % 360} 70% 30%))` }}
    >
      {initials}
    </div>
  );
};
