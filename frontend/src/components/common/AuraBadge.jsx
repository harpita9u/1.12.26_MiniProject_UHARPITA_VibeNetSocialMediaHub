import { Sparkles } from 'lucide-react';

export default function AuraBadge({ level = 1, color = '#6366f1', points, tierName }) {
  return (
    <span
      className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium border"
      style={{
        borderColor: `${color}55`,
        backgroundColor: `${color}18`,
        color: color,
      }}
      title={tierName ? `${tierName} (${points ?? 0} Aura)` : `Aura Level ${level}`}
    >
      <Sparkles className="w-3 h-3" />
      <span>Lv.{level}</span>
      {typeof points === 'number' && <span className="opacity-80">• {points}</span>}
    </span>
  );
}
