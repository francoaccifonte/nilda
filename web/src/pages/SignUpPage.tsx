import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { signUp, type Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import NewPasswordFields from "../auth/NewPasswordFields";
import TextField from "../components/TextField";
import type { Language } from "../i18n";

export default function SignUpPage() {
  const { t, i18n } = useTranslation();
  const { setMe } = useAuth();
  const [mismatch, setMismatch] = useState(false);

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
      footer={
        <Link to="/accounts/login/" className="underline">
          {t("auth.logIn")}
        </Link>
      }
    >
      <TextField
        label={t("auth.email")}
        name="email"
        type="email"
        autoComplete="email"
        required
      />
      <NewPasswordFields onMismatch={setMismatch} />
      <TextField
        label={t("auth.householdName")}
        name="household_name"
        maxLength={100}
        required
      />
    </AuthForm>
  );
}
