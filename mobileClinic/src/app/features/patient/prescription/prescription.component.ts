
import { Component, OnInit } from '@angular/core';
import { Location } from '@angular/common';

interface Prescription {
  id: number;
  medication_name: string;
  doctor: string;
  dosage: string;
  frequency: string;
  duration: string;
  prescribed_date: string;
  expiry_date?: string;
  instructions?: string;
  status: 'Active' | 'Completed' | 'Expired';
}

@Component({
  selector: 'app-prescription',
  templateUrl: './prescription.component.html',
  styleUrls: ['../patient-pages.scss']
})
export class PrescriptionsComponent implements OnInit {

  loading = false;
  error = '';

  prescriptions: Prescription[] = [];

  constructor(private location: Location) {}

  ngOnInit(): void {
    this.loadPrescriptions();
  }

  loadPrescriptions(): void {
    this.loading = true;
    this.error = '';

    // Temporary empty state until the API is connected.
    this.prescriptions = [];

    this.loading = false;
  }

  dayLabel(date: string): string {
    if (!date) {
      return '';
    }

    return new Date(`${date}T00:00:00`).toLocaleDateString('en-ZA', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  }

  goBack(): void {
    this.location.back();
  }
}
