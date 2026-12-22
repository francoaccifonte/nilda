import { Navigate } from "react-router";

import { useAuth } from "../auth/context";
import { todayIn } from "../log/dates";

/** Opens the log of today in the active household's time zone. */
export default function TodayLogPage() {
  const household = useAuth().me?.household;
  if (!household) return <Navigate to="/" replace />;
  return <Navigate to={`/log/${todayIn(household.time_zone)}/`} replace />;
}
