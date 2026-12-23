import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router";

import { logIn, type Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { acceptInvite, getInvite, signUpWithInvite } from "../api/invites";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import NewPasswordFields from "../auth/NewPasswordFields";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import PasswordField from "../components/PasswordField";
import TextField from "../components/TextField";
import type { Language } from "../i18n";

type Invite = { household?: string; error?: string };

export default function InvitePage() {
  const { t, i18n } = useTranslation();
  const { token = "" } = useParams();
  const { me, setMe } = useAuth();
  const navigate = useNavigate();
  const [invite, setInvite] = useState<Invite | null>(null);
  const [hasAccount, setHasAccount] = useState(false);
  const [mismatch, setMismatch] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const { status, data } = await getInvite(token);
        if (status !== 200) return setInvite({ error: errorDetail(data) });
        const { household_name } = data as { household_name: string };
        setInvite({ household: household_name });
      } catch {
        setInvite({ error: GENERIC_ERROR });
      }
    }
    void load();
  }, [token]);

  function enter(session: Me) {
    setMe(session);
    void navigate("/");
  }

  async function signUp({ email, password }: Record<string, string>) {
    const { status, data } = await signUpWithInvite(token, {
      email,
      password,
      language: i18n.resolvedLanguage as Language,
    });
    if (status === 201) {
      enter(data as Me);
      return null;
    }
    if ([404, 409, 422].includes(status)) return errorDetail(data);
    return GENERIC_ERROR;
  }

  /** Joins as the session's user; returns the error message, if any. */
  async function join() {
    try {
      const { status, data } = await acceptInvite(token);
      if (status !== 200) return errorDetail(data);
      enter(data as Me);
      return null;
    } catch {
      return GENERIC_ERROR;
    }
  }

  async function logInAndJoin(values: Record<string, string>) {
    const { status, data } = await logIn(values as Parameters<typeof logIn>[0]);
    if (status === 401 || status === 422) return errorDetail(data);
    if (status !== 200) return GENERIC_ERROR;
    const failure = await join();
    // Logged in either way: the page then offers to join, showing the failure.
    if (failure) {
      setMe(data as Me);
      setError(failure);
    }
    return null;
  }

  if (!invite) return null;
  if (!invite.household) {
    return (
      <Card>
        <p role="alert">{invite.error}</p>
      </Card>
    );
  }
  const title = t("invite.title", { household: invite.household });

  if (me) {
    return (
      <>
        <PageHeader title={title} />
        <Card>
          {error && (
            <p role="alert" className="mb-3 text-accent">
              {error}
            </p>
          )}
          <div className="flex items-center gap-3">
            <Button onClick={() => void join().then(setError)}>
              {t("invite.join")}
            </Button>
            <Link to="/" className="underline">
              {t("invite.home")}
            </Link>
          </div>
        </Card>
      </>
    );
  }

  return (
    <AuthForm
      // A fresh form, without the other mode's error.
      key={hasAccount ? "logIn" : "signUp"}
      title={title}
      submitLabel={hasAccount ? t("auth.logIn") : t("auth.signUp")}
      disabled={!hasAccount && mismatch}
      onSubmit={hasAccount ? logInAndJoin : signUp}
      footer={
        <Button
          variant="secondary"
          onClick={() => {
            setHasAccount(!hasAccount);
            setMismatch(false);
          }}
        >
          {hasAccount ? t("invite.newAccount") : t("invite.haveAccount")}
        </Button>
      }
    >
      <TextField
        label={t("auth.email")}
        name="email"
        type="email"
        autoComplete="email"
        required
      />
      {hasAccount ? (
        <PasswordField
          label={t("auth.password")}
          name="password"
          autoComplete="current-password"
          required
        />
      ) : (
        <NewPasswordFields onMismatch={setMismatch} />
      )}
    </AuthForm>
  );
}
