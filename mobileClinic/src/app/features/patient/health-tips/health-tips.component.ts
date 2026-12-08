
import { Component, OnInit } from '@angular/core';
import { Location } from '@angular/common';

interface HealthTip {
  id: number;
  title: string;
  description: string;
  category: string;
  icon: string;
  readTime: string;
  featured?: boolean;
  points: string[];
}

@Component({
  selector: 'app-health-tips',
  templateUrl: './health-tips.component.html',
  styleUrls: ['../patient-pages.scss',
    './health-tips.component.scss'
  ]
})
export class HealthTipsComponent implements OnInit {

  selectedCategory = 'All';

  categories = [
    'All',
    'Nutrition',
    'Exercise',
    'Mental Health',
    'Wellness'
  ];

  healthTips: HealthTip[] = [
    {
      id: 1,
      title: 'Build a balanced diet',
      description: 'Eating a variety of nutritious foods helps your body get the nutrients it needs.',
      category: 'Nutrition',
      icon: 'restaurant',
      readTime: '3 min read',
      featured: true,
      points: [
        'Eat a variety of fruits and vegetables.',
        'Choose whole grains where possible.',
        'Drink enough clean water throughout the day.',
        'Limit foods high in salt, sugar and unhealthy fats.'
      ]
    },
    {
      id: 2,
      title: 'Stay physically active',
      description: 'Regular physical activity supports your heart, muscles and overall wellbeing.',
      category: 'Exercise',
      icon: 'directions_run',
      readTime: '2 min read',
      points: [
        'Aim for regular movement throughout the week.',
        'Try walking, cycling or dancing.',
        'Start slowly and increase activity gradually.',
        'Choose activities that you enjoy.'
      ]
    },
    {
      id: 3,
      title: 'Take care of your mental health',
      description: 'Your mental wellbeing is an important part of your overall health.',
      category: 'Mental Health',
      icon: 'psychology',
      readTime: '3 min read',
      points: [
        'Make time for rest and relaxation.',
        'Talk to someone you trust when you feel overwhelmed.',
        'Maintain healthy sleep routines.',
        'Seek professional support when needed.'
      ]
    },
    {
      id: 4,
      title: 'Get enough quality sleep',
      description: 'Good sleep helps your body recover and supports concentration and mood.',
      category: 'Wellness',
      icon: 'bedtime',
      readTime: '2 min read',
      points: [
        'Try to maintain a consistent sleep schedule.',
        'Create a quiet and comfortable sleeping environment.',
        'Reduce screen time before bedtime.',
        'Avoid excessive caffeine late in the day.'
      ]
    },
    {
      id: 5,
      title: 'Maintain good hygiene',
      description: 'Simple hygiene practices can help reduce the spread of infections.',
      category: 'Wellness',
      icon: 'health_and_safety',
      readTime: '2 min read',
      points: [
        'Wash your hands regularly with soap and water.',
        'Cover your mouth when coughing or sneezing.',
        'Keep food preparation areas clean.',
        'Maintain good personal hygiene.'
      ]
    },
    {
      id: 6,
      title: 'Stay hydrated',
      description: 'Water helps regulate body temperature and supports normal body functions.',
      category: 'Nutrition',
      icon: 'water_drop',
      readTime: '2 min read',
      points: [
        'Drink water regularly throughout the day.',
        'Drink more when exercising or in hot weather.',
        'Carry a reusable water bottle.',
        'Choose water instead of sugary drinks more often.'
      ]
    }
  ];

  constructor(private location: Location) {}

  ngOnInit(): void {}

  get filteredTips(): HealthTip[] {
    if (this.selectedCategory === 'All') {
      return this.healthTips;
    }

    return this.healthTips.filter(
      tip => tip.category === this.selectedCategory
    );
  }

  selectCategory(category: string): void {
    this.selectedCategory = category;
  }

  goBack(): void {
    this.location.back();
  }
}
