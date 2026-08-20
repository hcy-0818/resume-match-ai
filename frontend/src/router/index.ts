import { createRouter, createWebHistory } from "vue-router";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", redirect: "/resumes" },
    {
      path: "/resumes",
      name: "resume-library",
      component: () => import("@/views/ResumeLibrary.vue"),
    },
    {
      path: "/resumes/:id",
      name: "resume-detail",
      component: () => import("@/views/ResumeDetail.vue"),
    },
    {
      path: "/jobs",
      name: "job-manage",
      component: () => import("@/views/JobManage.vue"),
    },
  ],
});

export default router;
