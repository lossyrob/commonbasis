"""Keep the Windows-only entry point for the original opt-in profile check."""

import os

from managed_profiles import main


if __name__ == "__main__":
    if os.name != "nt":
        raise SystemExit("Windows Credential Manager required")
    main()
