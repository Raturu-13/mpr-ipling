from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.db.models import Q # BARU: Untuk query database tingkat lanjut
import json
from .models import Room, Booking
from django.utils.dateparse import parse_datetime # <-- BARU: Untuk membaca waktu

# 1. Update: Kirim data Room (Ruangan) ke HTML
def calendar_view(request):
    # Mencari ruang D.1 - 111, jika belum ada otomatis dibuat dengan kapasitas default 20
    room, created = Room.objects.get_or_create(
        name="D.1 - 111", 
        defaults={'capacity': 20, 'color': '#3788d8'}
    )
    
    # Kirim 1 ruangan spesifik ini ke HTML (bukan daftar 'rooms' lagi)
    return render(request, 'booking/calendar.html', {'room': room})

# 2. (Sama seperti sebelumnya) Mengambil data untuk kalender
def get_bookings(request):
    bookings = Booking.objects.exclude(status='rejected')
    events = []
    for booking in bookings:
        bg_color = booking.room.color if booking.status == 'approved' else '#f39c12'
        events.append({
            'id': booking.id,
            'title': f"{booking.title}",
            'start': booking.start_time.isoformat(),
            'end': booking.end_time.isoformat(),
            'backgroundColor': bg_color,
            'borderColor': bg_color,
            'extendedProps': {
                'status': booking.status,
                'applicant_name': booking.applicant_name,
                'applicant_wa': booking.applicant_wa # Kirim No WA
            }
        })
    return JsonResponse(events, safe=False)

# 3. UPDATE TOTAL: create_booking (Cek Tabrakan Waktu & Auto Approve)
def create_booking(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            room = Room.objects.get(id=data['room_id'])
            
            # PERBAIKAN: Ubah teks dari form menjadi objek Datetime Python agar bisa dibandingkan
            start_waktu = parse_datetime(data['start_time'])
            end_waktu = parse_datetime(data['end_time'])

            # LOGIKA PENCEGAHAN DOUBLE BOOKING
            bentrok = Booking.objects.filter(
                room=room,
                status='approved',
                start_time__lt=end_waktu,
                end_time__gt=start_waktu
            ).exists()

            if bentrok:
                # PERBAIKAN PESAN: Pesan spesifik jika ruangan sudah dipakai
                return JsonResponse({
                    'status': 'error', 
                    'message': 'Maaf, jadwal ruang telah dipesan pada waktu tersebut. Silakan pilih waktu lain.'
                })

            # Jika kosong, lanjutkan simpan dan AUTO-APPROVE
            user = request.user if request.user.is_authenticated else User.objects.first()
            
            Booking.objects.create(
                room=room,
                user=user,
                title=data['title'],
                applicant_name=data['applicant_name'],
                applicant_role=data['applicant_role'],
                applicant_wa=data['applicant_wa'],
                start_time=start_waktu,
                end_time=end_waktu,
                status='approved'
            )
            return JsonResponse({'status': 'success', 'message': 'Berhasil! Ruangan berhasil dipesan.'})
        
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)