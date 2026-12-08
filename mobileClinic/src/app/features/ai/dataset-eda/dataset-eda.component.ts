
import { Component, OnInit } from '@angular/core';
import { ApiService } from '../../../core/services/api.service';

interface EdaColumn {
  name: string;
  dataType: string;
  missingValues: number;
  uniqueValues: number;
}

interface EdaResult {
  datasetName: string;
  stats: {
    records: number;
    features: number;
    missingValues: number;
    duplicates: number;
  };
  columns: EdaColumn[];
  missingByColumn: { [key: string]: number };
  preview: any[];
}

@Component({
  selector: 'app-dataset-eda',
  templateUrl: './dataset-eda.component.html',
  styleUrls: ['./dataset-eda.component.scss']
})
export class DatasetEdaComponent implements OnInit {

  datasetName = '';

  loading = false;
  uploading = false;

  errorMessage = '';
  uploadMessage = '';
  uploadError = '';

  datasetStats = {
    records: 0,
    features: 0,
    missingValues: 0,
    duplicates: 0
  };

  columns: EdaColumn[] = [];
  edaResult: EdaResult | null = null;

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    // Wait for the user to upload a dataset.
    // Do not automatically load the pre-loaded dataset.
  }

  onDatasetSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];

    this.uploadError = '';
    this.uploadMessage = '';
    this.errorMessage = '';

    if (!file) {
      return;
    }

    const isCsv =
      file.name.toLowerCase().endsWith('.csv') ||
      file.type === 'text/csv';

    if (!isCsv) {
      this.uploadError = 'Please select a valid CSV file.';
      input.value = '';
      return;
    }

    if (file.size === 0) {
      this.uploadError = 'The selected file is empty.';
      input.value = '';
      return;
    }

    this.uploadDataset(file, input);
  }

  private uploadDataset(
    file: File,
    input: HTMLInputElement
  ): void {

    this.uploading = true;
    this.uploadError = '';
    this.uploadMessage = '';

    const formData = new FormData();
    formData.append('dataset', file, file.name);

    this.apiService.uploadDataset(formData).subscribe({
      next: (response: any) => {

        if (response.success === false) {
          this.uploadError =
            response.message || 'Dataset upload failed.';

          this.uploading = false;
          input.value = '';
          return;
        }

        this.uploadMessage =
          response.message || 'Dataset uploaded successfully.';

        this.uploading = false;

        // Retrieve EDA for the newly uploaded dataset.
        this.loadDatasetEda();

        input.value = '';
      },

      error: (error: any) => {
        console.error('Dataset upload failed:', error);

        this.uploadError =
          error.error?.message ||
          'Unable to upload dataset. Please try again.';

        this.uploading = false;
        input.value = '';
      }
    });
  }

  loadDatasetEda(): void {
    this.loading = true;
    this.errorMessage = '';

    this.apiService.getCurrentDatasetEda().subscribe({
      next: (response: any) => {

        const result: EdaResult = response.data;

        if (!result) {
          this.edaResult = null;
          this.datasetName = '';
          this.columns = [];
          this.loading = false;
          return;
        }

        this.edaResult = result;
        this.datasetName = result.datasetName;
        this.datasetStats = result.stats;
        this.columns = result.columns;

        this.loading = false;
      },

      error: (error: any) => {
        console.error('Failed to load dataset EDA:', error);

        this.errorMessage =
          error.error?.message ||
          'Unable to load dataset analysis. Please try again.';

        this.loading = false;
      }
    });
  }
}
