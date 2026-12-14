import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { signUp, type Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import PasswordField from "../components/PasswordField";
import TextField from "../components/TextField";
import type { Language } from "../i18n";

// Error messages are English only, by design.
const PASSWORD_MISMATCH = "Passwords don't match.";

export default function SignUpPage() {
  const { t, i18n } = useTranslation();
  const { setMe } = useAuth();
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const mismatch = password !== confirmation;

  async function submit(values: Record<string, string>) {
    const { email, password, household_name } = values;
    const { status, data } = await signUp({
      email,
      password,
      household_name,
      language: i18n.resolvedLanguage as Language,
    });
    if (status === 201) {
      setMe(data as Me);
      return null;
    }
    if (status === 409 || status === 422) return errorDetail(data);
    return GENERIC_ERROR;
  }

  return (
    <AuthForm
      title={t("auth.signUp")}
      submitLabel={t("auth.signUp")}
      disabled={mismatch}
      onSubmit={submit}
      footer={<Link to="/accounts/login/">{t("auth.logIn")}</Link>}
    >
      <TextField
        label={t("auth.email")}
        name="email"
        type="email"
        autoComplete="email"
        required
      />
      <PasswordField
        label={t("auth.password")}
        name="password"
        autoComplete="new-password"
        required
        onChange={(event) => setPassword(event.target.value)}
      />
      <PasswordField
        label={t("auth.confirmPassword")}
        name="password_confirmation"
        autoComplete="new-password"
        required
        onChange={(event) => setConfirmation(event.target.value)}
      />
      {confirmation && mismatch && (
        <p role="alert" className="mb-3 text-red-700">
          {PASSWORD_MISMATCH}
        </p>
      )}
      <TextField
        label={t("auth.householdName")}
        name="household_name"
        maxLength={100}
        required
      />
    </AuthForm>
  );
}
