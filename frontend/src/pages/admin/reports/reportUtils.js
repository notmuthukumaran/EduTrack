// Format Indian Currency

export function formatMoney(value) {

    return Number(value || 0).toLocaleString("en-IN", {
        style: "currency",
        currency: "INR",
    });

}


// Format Display Labels

export function formatLabel(value) {

    return value
        .replaceAll("_", " ")
        .replace(/\b\w/g, (letter) => letter.toUpperCase());

}


// Retrieve Nested Object Values

export function getValue(row, path) {

    return path.split(".").reduce(
        (value, key) => value?.[key],
        row
    );

}


// Download Report Files

export function downloadFile(blob, filename) {

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);

    link.click();

    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);

}