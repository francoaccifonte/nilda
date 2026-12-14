import { useState } from "react";
import { useTranslation } from "react-i18next";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { createInvite } from "../api/households";
import Button from "../components/Button";
import TextField from "../components/TextField";

// Error messages are English only, by design.
const COPY_FAILED = "Couldn't copy. Select the link and copy it.";

export default function InviteLink({ householdId }: { householdId: number }) {
  const { t } = useTranslation();
  const [link, setLink] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function create() {
    setPending(true);
    setError(null);
    try {
      const { status, data } = await createInvite(householdId);
      if (status !== 201) return setError(errorDetail(data));
      const { token } = data as { token: string };
      setLink(`${window.location.origin}/accounts/invite/${token}/`);
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      setPending(false);
    }
  }

  async function copy(text: string) {
    setError(null);
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      setError(COPY_FAILED);
    }
  }

  return (
    <div className="mt-4">
      {link && (
        <>
          <TextField
            label={t("invite.link")}
            value={link}
            readOnly
            onFocus={(event) => event.target.select()}
            action={
              <Button variant="secondary" onClick={() => void copy(link)}>
                {t("invite.copy")}
              </Button>
            }
          />
          <p className="mb-3 text-sm">{t("invite.hint")}</p>
        </>
      )}
      {error && (
        <p role="alert" className="mb-3 text-red-700">
          {error}
        </p>
      )}
      <Button disabled={pending} onClick={() => void create()}>
        {t("invite.create")}
      </Button>
    </div>
  );
}
