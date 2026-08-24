import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";

export function DemoBanner() {
  return (
    <div className="sticky top-0 z-40 border-b border-amber-300/30 bg-amber-500/10 px-6 py-3 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 text-sm text-amber-100">
        <p>
          You&apos;re viewing a demo — data is read-only sample data. Register for full access.
        </p>
        <Button asChild size="sm" variant="outline" className="border-amber-200/40 bg-transparent text-amber-50 hover:bg-amber-500/20">
          <Link to="/register">Register</Link>
        </Button>
      </div>
    </div>
  );
}
