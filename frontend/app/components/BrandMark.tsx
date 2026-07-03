export default function BrandMark({ className = "" }: { className?: string }) {
  return (
    <span className={`font-display font-extrabold tracking-tight ${className}`}>
      <span className="text-slate-900">Policy</span>
      <span className="text-gradient">Forge</span>
    </span>
  );
}
