import { useQuery } from "@tanstack/react-query";

import { getInstituteBranding } from "../api/settings";

export function useBranding() {
  const { data } = useQuery({
    queryKey: ["institute-branding"],
    queryFn: getInstituteBranding,
    staleTime: 60000,
  });

  return {
    instituteName: data?.institute_name || "EduTrack",
    tagline: data?.tagline || "",
    logo: data?.logo || null,
    coverImage: data?.cover_image || null,
    favicon: data?.favicon || null,
    primaryColor: data?.primary_color || "#2563EB",
    secondaryColor: data?.secondary_color || "#0F172A",
  };
}