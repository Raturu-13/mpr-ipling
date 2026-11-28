# models.py
from django.db import models
from django.contrib.auth.models import User

class Room(models.Model):
    name = models.CharField(max_length=100)
    capacity = models.IntegerField()
    color = models.CharField(max_length=7, default="#3788d8") # Warna untuk kalender (Hex code)

    def __str__(self):
        return self.name

class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Menunggu Persetujuan'),
        ('approved', 'Disetujui'),
        ('rejected', 'Ditolak'),
    )
    
    # Kriteria Pemohon Baru
    ROLE_CHOICES = (
        ('dosen', 'Dosen/Tendik'),
        ('mahasiswa', 'Mahasiswa'),
        ('hima', 'HIMA'),
    )

    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # 2 Kolom Baru:
    applicant_name = models.CharField(max_length=100, default='-') 
    applicant_role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='mahasiswa')
    applicant_wa = models.CharField(max_length=20, default='-', help_text="Nomor WhatsApp")
    
    title = models.CharField(max_length=200, help_text="Contoh: Rapat HIMA, Kelas Pengganti")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"{self.title} - {self.room.name}"