import { useState } from "react";
import { useTranslation } from "react-i18next";

import PasswordField from "../components/PasswordField";

// Error messages are English only, by design.
const PASSWORD_MISMATCH = "Passwords don't match.";

/** Password and its confirmation, for a form that sets a new password. */
export default function NewPasswordFields({
  onMismatch,
}: {
  onMismatch: (mismatch: boolean) => void;
}) {
  const { t } = useTranslation();
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");

  return (
    <>
      <PasswordField
        label={t("auth.password")}
        name="password"
        autoComplete="new-password"
        required
        onChange={(event) => {
          setPassword(event.target.value);
          onMismatch(event.target.value !== confirmation);
        }}
      />
      <PasswordField
        label={t("auth.confirmPassword")}
        name="password_confirmation"
        autoComplete="new-password"
        required
        onChange={(event) => {
          setConfirmation(event.target.value);
          onMismatch(event.target.value !== password);
        }}
      />
      {confirmation && password !== confirmation && (
        <p role="alert" className="mb-3 text-red-700">
          {PASSWORD_MISMATCH}
        </p>
      )}
    </>
  );
}
