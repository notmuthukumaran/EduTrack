import { useEffect } from "react";
import { useBranding } from "../../hooks/useBranding";

export default function BrandingManager() {

  const {
    instituteName,
    favicon,
    logo,
    primaryColor,
    secondaryColor,
  } = useBranding();

  useEffect(() => {

    document.title = `${instituteName} | EduTrack`;

    document.documentElement.style.setProperty(
      "--color-primary",
      primaryColor
    );

    document.documentElement.style.setProperty(
      "--color-secondary",
      secondaryColor
    );

    let link = document.querySelector("link[rel='icon']");

    if (!link) {
      link = document.createElement("link");
      link.rel = "icon";
      document.head.appendChild(link);
    }

    link.href = favicon || logo || `${import.meta.env.BASE_URL}favicon.svg`;

  }, [
    instituteName,
    favicon,
    logo,
    primaryColor,
    secondaryColor,
  ]);

  return null;
}