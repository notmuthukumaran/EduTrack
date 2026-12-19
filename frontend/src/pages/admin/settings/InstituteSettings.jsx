import { useState } from "react";

import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";

import { Save, MapPin } from "lucide-react";
import { toast } from "sonner";

import {
  getInstituteSettings,
  updateInstituteSettings,
  updateInstituteLocation,
} from "../../../api/settings";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";

import { getApiError } from "../../../utils/apiError";
import { settingsSections } from "./settingsConfig";


const inputClass =
  "min-w-0 w-full min-h-11 rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-base sm:text-sm outline-none focus:border-blue-500";


function SettingsEditor({ data }) {

  const queryClient = useQueryClient();

  const [activeSection, setActiveSection] = useState("branding");

  const [form, setForm] = useState(data.settings);

  const [files, setFiles] = useState({});

  const [errors, setErrors] = useState({});

  const [location, setLocation] = useState({
    latitude: data.location?.latitude ?? "",
    longitude: data.location?.longitude ?? "",
    radius: data.location?.radius ?? 100,
  });


  const settingsMutation = useMutation({

    mutationFn: updateInstituteSettings,

    onSuccess: (response) => {

      setForm(response.settings);
      setFiles({});
      setErrors({});

      queryClient.invalidateQueries({
        queryKey: ["institute-settings"],
      });

      queryClient.invalidateQueries({
        queryKey: ["institute-branding"],
      });

      toast.success("Institute settings saved successfully.");
    },

    onError: (error) => {

      setErrors(
        error.response?.data?.errors ||
        error.response?.data ||
        {}
      );

      toast.error(getApiError(error));
    },
  });


  const locationMutation = useMutation({

    mutationFn: updateInstituteLocation,

    onSuccess: (response) => {

      setLocation({
        latitude: response.location.latitude,
        longitude: response.location.longitude,
        radius: response.location.radius,
      });

      queryClient.invalidateQueries({
        queryKey: ["institute-settings"],
      });

      toast.success("Institute location updated.");
    },

    onError: (error) => {

      setErrors(
        error.response?.data?.errors ||
        error.response?.data ||
        {}
      );

      toast.error(getApiError(error));
    },
  });


  const section = settingsSections.find(
    (item) => item.id === activeSection
  );


  function handleChange(name, value) {

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setErrors((previous) => ({
      ...previous,
      [name]: null,
    }));
  }


  function handleFile(name, file) {

    if (!file) return;

    if (file.size > 2 * 1024 * 1024) {

      toast.error("Image size must not exceed 2 MB.");

      return;
    }

    setFiles((previous) => ({
      ...previous,
      [name]: file,
    }));
  }


  function saveSettings(event) {

    event.preventDefault();

    const payload = new FormData();

    section.fields.forEach((field) => {

      if (field.type === "file") {

        if (files[field.name]) {

          payload.append(
            field.name,
            files[field.name]
          );
        }

      } else {

        payload.append(
          field.name,
          form[field.name] ?? ""
        );
      }
    });

    setErrors({});

    settingsMutation.mutate(payload);
  }


  function saveLocation(event) {

    event.preventDefault();

    setErrors({});

    locationMutation.mutate(location);
  }


  function getCurrentLocation() {

    if (!navigator.geolocation) {

      toast.error("Geolocation is not supported.");

      return;
    }

    navigator.geolocation.getCurrentPosition(

      (position) => {

        setLocation((previous) => ({
          ...previous,
          latitude: position.coords.latitude.toFixed(6),
          longitude: position.coords.longitude.toFixed(6),
        }));

        toast.success(
          "Location captured. Verify it before saving."
        );
      },

      () => {

        toast.error(
          "Unable to access your location."
        );
      },

      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 0,
      }
    );
  }


  function renderField(field) {

    const value = form[field.name] ?? "";

    const commonProps = {
      id: field.name,
      name: field.name,
      className: inputClass,
      disabled: settingsMutation.isPending,
    };

    if (field.type === "file") {

      return (
        <div className="space-y-3">

          {value && (
            <img
              src={value}
              alt={field.label}
              className="h-24 max-w-full rounded-lg border object-contain"
            />
          )}

          <input
            {...commonProps}
            type="file"
            accept=".jpg,.jpeg,.png,.webp"
            onChange={(event) =>
              handleFile(
                field.name,
                event.target.files[0]
              )
            }
          />

          {files[field.name] && (
            <p className="text-sm text-blue-600">
              Selected: {files[field.name].name}
            </p>
          )}

          <p className="text-xs text-slate-500">
            Maximum image size: 2 MB
          </p>

        </div>
      );
    }

    if (field.type === "checkbox") {

      return (
        <input
          id={field.name}
          type="checkbox"
          checked={Boolean(value)}
          disabled={settingsMutation.isPending}
          onChange={(event) =>
            handleChange(
              field.name,
              event.target.checked
            )
          }
          className="h-5 w-5 accent-blue-600"
        />
      );
    }

    if (field.type === "select") {

      return (
        <select
          {...commonProps}
          value={value}
          onChange={(event) =>
            handleChange(field.name, event.target.value)
          }
        >
          {field.options.map((option) => (
            <option
              key={option.value}
              value={option.value}
            >
              {option.label}
            </option>
          ))}
        </select>
      );
    }

    if (field.type === "textarea") {

      return (
        <textarea
          {...commonProps}
          rows={4}
          value={value}
          onChange={(event) =>
            handleChange(field.name, event.target.value)
          }
        />
      );
    }

    return (
      <input
        {...commonProps}
        type={field.type || "text"}
        min={field.min}
        max={field.max}
        value={
          field.type === "time"
            ? String(value).slice(0, 5)
            : value
        }
        onChange={(event) =>
          handleChange(field.name, event.target.value)
        }
      />
    );
  }


  return (

    <div className="space-y-6">

      <PageHeader
        title="Institute Settings"
        description="Manage institute branding and configuration."
      />

      <div className="rounded-xl border border-slate-200 bg-white p-4">

        <div className="flex flex-wrap gap-2">

          {[
            ...settingsSections,
            {
              id: "location",
              title: "GPS Location",
            },
          ].map((item) => (

            <button
              key={item.id}
              type="button"
              disabled={
                settingsMutation.isPending ||
                locationMutation.isPending
              }
              onClick={() => {
                setActiveSection(item.id);
                setErrors({});
              }}
              className={`min-h-11 rounded-lg px-4 py-2 text-sm font-medium ${
                activeSection === item.id
                  ? "bg-blue-600 text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {item.title}
            </button>

          ))}

        </div>

      </div>

      {activeSection === "location" ? (

        <form
          onSubmit={saveLocation}
          className="space-y-6 rounded-xl border border-slate-200 bg-white p-4 sm:p-6"
        >

          <h2 className="text-lg font-semibold">
            Institute GPS Location
          </h2>

          <button
            type="button"
            onClick={getCurrentLocation}
            disabled={locationMutation.isPending}
            className="flex items-center gap-2 rounded-lg bg-slate-100 px-4 py-2 text-sm"
          >
            <MapPin size={18} />
            Use Current Location
          </button>

          <div className="grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            {[
              {
                name: "latitude",
                label: "Latitude",
                min: -90,
                max: 90,
                step: "0.000001",
              },
              {
                name: "longitude",
                label: "Longitude",
                min: -180,
                max: 180,
                step: "0.000001",
              },
              {
                name: "radius",
                label: "Geofence Radius (Metres)",
                min: 10,
                max: 1000,
                step: "1",
              },
            ].map((field) => (

              <div key={field.name}>

                <label
                  htmlFor={field.name}
                  className="mb-2 block text-sm font-medium"
                >
                  {field.label}
                </label>

                <input
                  id={field.name}
                  type="number"
                  required
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  value={location[field.name]}
                  disabled={locationMutation.isPending}
                  onChange={(event) =>
                    setLocation((previous) => ({
                      ...previous,
                      [field.name]: event.target.value,
                    }))
                  }
                  className={inputClass}
                />

                {errors[field.name] && (
                  <p className="mt-1 text-sm text-red-600">
                    {String(errors[field.name])}
                  </p>
                )}

              </div>

            ))}

          </div>

          <button
            type="submit"
            disabled={locationMutation.isPending}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-white disabled:opacity-50"
          >
            <Save size={18} />

            {locationMutation.isPending
              ? "Saving..."
              : "Save Location"}
          </button>

        </form>

      ) : (

        <form
          key={activeSection}
          onSubmit={saveSettings}
          className="space-y-6 rounded-xl border border-slate-200 bg-white p-4 sm:p-6"
        >

          <h2 className="text-lg font-semibold">
            {section.title}
          </h2>

          <div className="grid min-w-0 gap-4 sm:gap-5 md:grid-cols-2">

            {section.fields.map((field) => (

              <div key={field.name}>

                <label
                  htmlFor={field.name}
                  className="mb-2 block text-sm font-medium text-slate-700"
                >
                  {field.label}
                </label>

                {renderField(field)}

                {errors[field.name] && (
                  <p className="mt-1 text-sm text-red-600">
                    {String(errors[field.name])}
                  </p>
                )}

              </div>

            ))}

          </div>

          {errors.non_field_errors && (
            <p className="text-sm text-red-600">
              {String(errors.non_field_errors)}
            </p>
          )}

          {errors.__all__ && (
            <p className="text-sm text-red-600">
              {String(errors.__all__)}
            </p>
          )}

          <button
            type="submit"
            disabled={settingsMutation.isPending}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-white disabled:opacity-50"
          >
            <Save size={18} />

            {settingsMutation.isPending
              ? "Saving..."
              : "Save Settings"}
          </button>

        </form>

      )}

    </div>
  );
}


export default function InstituteSettings() {

  const { data, isPending, isError, error, refetch } = useQuery({

    queryKey: ["institute-settings"],

    queryFn: getInstituteSettings,
  });

  if (isPending) {

    return <LoadingState message="Loading institute settings..." />;
  }

  if (isError) {

    return (
      <ErrorState
        title="Unable to load settings"
        message={getApiError(error)}
        onRetry={refetch}
      />
    );
  }

  return <SettingsEditor data={data} />;
}