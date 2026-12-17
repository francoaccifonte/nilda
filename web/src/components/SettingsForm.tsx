import type { FormEvent, ReactNode } from "react";
import { useTranslation } from "react-i18next";

import Button from "./Button";

type Props = {
  label: string;
  dirty: boolean;
  pending: boolean;
  saved: boolean;
  error: string | null;
  /** The changes can't be saved as they are. */
  invalid?: boolean;
  onSave: () => void;
  onDiscard: () => void;
  children: ReactNode;
};

/** A group of settings, saved or discarded together. */
export default function SettingsForm(props: Props) {
  const { label, dirty, pending, saved, error, invalid, children } = props;
  const { t } = useTranslation();

  function submit(event: FormEvent) {
    event.preventDefault();
    props.onSave();
  }

  return (
    <form aria-label={label} onSubmit={submit}>
      {/* No edits while saving: the answer replaces them. */}
      <fieldset disabled={pending}>
        {children}
        <div className="mt-4 flex gap-2">
          <Button type="submit" disabled={!dirty || invalid}>
            {t("settings.save")}
          </Button>
          <Button
            variant="secondary"
            disabled={!dirty}
            onClick={props.onDiscard}
          >
            {t("settings.discard")}
          </Button>
        </div>
      </fieldset>
      {saved && (
        <p role="status" className="mt-3">
          {t("settings.saved")}
        </p>
      )}
      {error && (
        <p role="alert" className="mt-3 text-red-700">
          {error}
        </p>
      )}
    </form>
  );
}
