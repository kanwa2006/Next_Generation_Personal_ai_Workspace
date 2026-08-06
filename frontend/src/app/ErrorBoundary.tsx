import { Component, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen items-center justify-center px-6 text-center">
          <div className="animate-px-scale-in rounded-hero border border-hairline bg-surface-glass p-8 shadow-elevated backdrop-blur-xl">
            <p className="font-ui text-lg font-medium text-text-primary">
              Something went wrong on our side. Your data is safe.
            </p>
            <button
              className="mt-4 text-sm text-accent-highlight underline underline-offset-2 hover:text-accent-glow"
              onClick={() => window.location.reload()}
            >
              Reload
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
