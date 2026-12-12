import { type StudioEnv, jsonRes, tursoQuery } from "./_lib";

export const onRequestPost: PagesFunction<StudioEnv> = async ({ request, env }) => {
  const { video_id, post_id, live_url } = (await request.json()) as { video_id?: number; post_id?: number; live_url?: string };
  if (video_id) {
    await tursoQuery(env, "UPDATE vf_videos SET status='uploaded', uploaded_at=datetime('now'), live_url=? WHERE id=?", [live_url || null, video_id]);
  }
  if (post_id) {
    await tursoQuery(env, "UPDATE vf_posts SET status='uploaded' WHERE id=?", [post_id]);
  }
  return jsonRes({ ok: true });
};
