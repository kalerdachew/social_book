from django.urls import path
from .import views
urlpatterns=[
    path('',views.index,name="index"),
    path('signup/',views.signup,name="signup"),
    path('signin/',views.signin,name="signin"),
    path('logout/',views.logout,name="logout"),
    path('profile/',views.profile,name="profile"),
    path('setting/',views.setting,name="setting"),
    path('search/',views.search,name="search"),
    path('upload/',views.upload,name='upload'),
    path('like/<uuid:post_id>',views.like_post,name='like_post'),
    path('dislike/<uuid:post_id>',views.dislike_post,name='dislike_post'),
   path('follow/<str:username>/', views.follow_user, name='follow'),
   path('unfollow/<str:username>/', views.unfollow_user, name='unfollow'),
   path('delete-post/<uuid:post_id>/',views.delete_post, name='delete_post'), 
   path('notifications/', views.notifications, name='notifications'),
   path('messages/', views.inbox, name='inbox'),
   path('messages/<str:username>/', views.chat, name='chat'),
]