from django.urls import path
from pharmacy.views import *

app_name='pharmacy'

urlpatterns = [
    path('recieved_orders/',recieved_orders,name='recieved_orders'),

    path('',home,name='home'),

    path('createAccount/',createAccount,name='createAccount'),
    path('userlogin/',userlogin,name='userlogin'),
    path('passwordchange/',userChangePassword,name='passwordchange'),

    path('patientAdd/',patientAdd,name='patientAdd'),
    path('getPatient/',getPatient,name='getPatient'),
    path('deletePatient/',deletePatient,name='deletePatient'),
    path('patientUpdate/',patientUpdate,name='patientUpdate'),

    path('stateLicensure/',stateLicensure,name='stateLicensure'),
    path('getstateLicensure/',getstateLicensure,name='getstateLicensure'),
    path('getstateLicensures/',getstateLicensures,name='getstateLicensures'),
    path('updatestateLicensure/',updatestateLicensure,name='updatestateLicensure'),
    path('deletestateLicensure/',deletestateLicensure,name='deletestateLicensure'),

    path('chemicals/',chemicals,name='chemicals'),
    path('getChemicals/',getChemicals,name='getChemicals'),
    path('updateChemical/',updateChemical,name='updateChemical'),
    path('getChemical/',getChemical,name='getChemical'),
    path('deleteChemical/',deleteChemical,name='deleteChemical'),

    path('catalogLots/',catalogLots,name='catalogLots'),
    path('getcatalogLots/',getcatalogLots,name='getcatalogLots'),
    path('updatecatalogLot/',updatecatalogLot,name='updatecatalogLot'),
    path('getcatalogLot/',getcatalogLot,name='getcatalogLot'),
    path('deletecatalogLot/',deletecatalogLot,name='deletecatalogLot'),
]
