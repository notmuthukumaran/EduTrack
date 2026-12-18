import { GraduationCap } from "lucide-react";
import { useBranding } from "../../hooks/useBranding";

export default function InstituteLogo({ size = 44 }) {
  const { logo, primaryColor } = useBranding();

  return logo ? (
    <img
      src={logo}
      alt="Institute logo"
      style={{ width: size, height: size }}
      className="shrink-0 rounded-lg bg-white object-contain p-1"
    />
  ) : (
    <div
      style={{
        width: size,
        height: size,
        backgroundColor: primaryColor,
      }}
      className="flex shrink-0 items-center justify-center rounded-lg text-white"
    >
      <GraduationCap size={size * 0.6} />
    </div>
  );
}