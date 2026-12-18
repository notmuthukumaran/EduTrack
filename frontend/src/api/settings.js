import api from "./axios";

export const getInstituteBranding = async () => {
  const response = await api.get("settings/branding/");
  return response.data;
};

export const getInstituteSettings = async () => {
  const response = await api.get("settings/institute/");
  return response.data;
};

export const updateInstituteSettings = async (data) => {
  const response = await api.patch(
    "settings/institute/",
    data,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};

export const getInstituteLocation = async () => {
  const response = await api.get("settings/location/");
  return response.data;
};

export const updateInstituteLocation = async (data) => {
  const response = await api.patch(
    "settings/location/",
    data
  );

  return response.data;
};