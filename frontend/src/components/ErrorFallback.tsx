import type { FallbackProps } from "react-error-boundary";

function ErrorFallback({ error, resetErrorBoundary }: FallbackProps) {
  const message =
    error instanceof Error
      ? error.message
      : "An unexpected error occurred.";

  return (
    <main className="min-h-screen bg-gray-100 flex items-center justify-center p-6">
      <div
        role="alert"
        className="max-w-md w-full bg-white rounded-xl shadow-md p-6 border border-red-200"
      >
        <h1 className="text-xl font-bold text-red-700 mb-2">
          Something went wrong
        </h1>
        <p className="text-sm text-gray-700 mb-4">{message}</p>
        <button
          type="button"
          onClick={resetErrorBoundary}
          className="px-4 py-2 rounded-lg bg-blue-600 text-white text-sm font-medium hover:bg-blue-700"
        >
          Reload page
        </button>
      </div>
    </main>
  );
}

export default ErrorFallback;
