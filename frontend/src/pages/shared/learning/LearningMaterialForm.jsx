import { useState } from "react";

import {
    Link,
    useParams,
    useNavigate,
} from "react-router-dom";

import {
    useQuery,
    useMutation,
    useQueryClient,
} from "@tanstack/react-query";

import { toast } from "sonner";
import { ArrowLeft, Save } from "lucide-react";

import { useAuth } from "../../../hooks/useAuth";

import {
    getLearningMaterialOptions,
    getLearningMaterial,
    createLearningMaterial,
    updateLearningMaterial,
} from "../../../api/learning";

import PageHeader from "../../../components/common/PageHeader";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";


const inputClass =
    "w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500";


function MaterialEditor({ material, options, basePath }) {

    const navigate = useNavigate();

    const queryClient = useQueryClient();

    const [form, setForm] = useState({

        course: material?.course || "",
        topic: material?.topic || "",
        title: material?.title || "",
        description: material?.description || "",
        material_type: material?.material_type || "other",
        resource_url: material?.resource_url || "",

    });

    const [errors, setErrors] = useState({});


    const mutation = useMutation({

        mutationFn: (payload) => material
            ? updateLearningMaterial(material.id, payload)
            : createLearningMaterial(payload),

        onSuccess: (data) => {

            toast.success(data.message);

            queryClient.invalidateQueries({
                queryKey: ["learning-materials"],
            });

            queryClient.invalidateQueries({
                queryKey: ["learning-material-detail"],
            });

            queryClient.invalidateQueries({
                queryKey: ["learning-dashboard"],
            });

            navigate(`${basePath}/materials`);

        },

        onError: (error) => {

            setErrors(error.response?.data?.errors || {});

            toast.error(
                error.response?.data?.message ||
                "Unable to save learning material."
            );

        },

    });


    const handleChange = (event) => {

        const { name, value } = event.target;

        setForm((previous) => ({

            ...previous,

            [name]: value,

            ...(name === "course" ? { topic: "" } : {}),

        }));

        setErrors((previous) => ({
            ...previous,
            [name]: [],
        }));

    };


    const handleSubmit = (event) => {

        event.preventDefault();

        setErrors({});

        mutation.mutate({

            ...form,

            course: Number(form.course),

            topic: form.topic ? Number(form.topic) : null,

        });

    };


    const fieldError = (name) => (

        errors[name]?.map((error, index) => (

            <p key={index} className="mt-1 text-sm text-red-600">
                {error.message || error}
            </p>

        ))

    );


    const topics = options.topics.filter(
        (topic) => String(topic.course) === String(form.course)
    );


    return (

        <form
            onSubmit={handleSubmit}
            className="max-w-3xl space-y-5 rounded-xl border bg-white p-6"
        >

            {fieldError("__all__")}

            <div>

                <label className="mb-1 block text-sm font-medium">
                    Course *
                </label>

                <select
                    name="course"
                    value={form.course}
                    onChange={handleChange}
                    disabled={Boolean(material)}
                    required
                    className={inputClass}
                >

                    <option value="">Select Course</option>

                    {options.courses.map((course) => (

                        <option key={course.id} value={course.id}>
                            {course.course_name}
                        </option>

                    ))}

                </select>

                {fieldError("course")}

            </div>


            <div>

                <label className="mb-1 block text-sm font-medium">
                    Topic
                </label>

                <select
                    name="topic"
                    value={form.topic}
                    onChange={handleChange}
                    disabled={!form.course}
                    className={inputClass}
                >

                    <option value="">General Course Material</option>

                    {topics.map((topic) => (

                        <option key={topic.id} value={topic.id}>
                            {topic.topic_name}
                        </option>

                    ))}

                </select>

                {fieldError("topic")}

            </div>


            <div>

                <label className="mb-1 block text-sm font-medium">
                    Material Title *
                </label>

                <input
                    name="title"
                    value={form.title}
                    onChange={handleChange}
                    maxLength={200}
                    required
                    className={inputClass}
                />

                {fieldError("title")}

            </div>


            <div>

                <label className="mb-1 block text-sm font-medium">
                    Material Type *
                </label>

                <select
                    name="material_type"
                    value={form.material_type}
                    onChange={handleChange}
                    required
                    className={inputClass}
                >

                    {options.material_types.map((type) => (

                        <option key={type.value} value={type.value}>
                            {type.label}
                        </option>

                    ))}

                </select>

                {fieldError("material_type")}

            </div>


            <div>

                <label className="mb-1 block text-sm font-medium">
                    Resource URL *
                </label>

                <input
                    type="url"
                    name="resource_url"
                    value={form.resource_url}
                    onChange={handleChange}
                    placeholder="https://example.com"
                    maxLength={1000}
                    required
                    className={inputClass}
                />

                {fieldError("resource_url")}

            </div>


            <div>

                <label className="mb-1 block text-sm font-medium">
                    Description
                </label>

                <textarea
                    name="description"
                    value={form.description}
                    onChange={handleChange}
                    rows={5}
                    maxLength={2000}
                    className={inputClass}
                />

                {fieldError("description")}

            </div>


            <div className="flex gap-3">

                <button
                    type="submit"
                    disabled={mutation.isPending}
                    className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2 text-white disabled:opacity-50"
                >

                    <Save size={18} />

                    {mutation.isPending
                        ? "Saving..."
                        : "Save Material"}

                </button>

                <Link
                    to={`${basePath}/materials`}
                    className="rounded-lg border px-5 py-2"
                >

                    Cancel

                </Link>

            </div>

        </form>

    );

}


export default function LearningMaterialForm() {

    const { id } = useParams();

    const { user } = useAuth();

    const basePath = `/${user.role}/learning`;

    const canManage = ["admin", "trainer"].includes(user.role);


    const optionsQuery = useQuery({

        queryKey: ["learning-material-options", user.id],

        queryFn: getLearningMaterialOptions,

        enabled: canManage,

    });


    const materialQuery = useQuery({

        queryKey: ["learning-material-detail", user.id, id],

        queryFn: () => getLearningMaterial(id),

        enabled: canManage && Boolean(id),

    });


    if (!canManage) {

        return <ErrorState title="Access denied" />;

    }


    if (
        optionsQuery.isPending ||
        (id && materialQuery.isPending)
    ) {

        return <LoadingState message="Loading material form..." />;

    }


    if (optionsQuery.isError || materialQuery.isError) {

        return (

            <ErrorState
                title="Unable to load material form"
                onRetry={() => {

                    optionsQuery.refetch();

                    if (id) materialQuery.refetch();

                }}
            />

        );

    }


    return (

        <div className="space-y-6">

            <Link
                to={`${basePath}/materials`}
                className="inline-flex items-center gap-2 text-sm text-blue-600"
            >

                <ArrowLeft size={18} />

                Back to Learning Materials

            </Link>

            <PageHeader
                title={id ? "Edit Learning Material" : "Add Learning Material"}
                description="Provide course resources using external links."
            />

            <MaterialEditor
                key={id || "new"}
                material={materialQuery.data?.material}
                options={optionsQuery.data}
                basePath={basePath}
            />

        </div>

    );

}