type LoadingProps = {
  message?: string;
};

export default function Loading({
  message = 'Loading...',
}: LoadingProps) {
  return (
    <div className="thinking" role="status" aria-live="polite">
      <i />
      <i />
      <i />
      <span>{message}</span>
    </div>
  );
}
