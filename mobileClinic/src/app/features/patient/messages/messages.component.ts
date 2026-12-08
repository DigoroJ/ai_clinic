
import { Component, OnInit } from '@angular/core';
import { Location } from '@angular/common';

interface Message {
  id: number;
  sender: 'patient' | 'clinic';
  content: string;
  sentAt: Date;
  read: boolean;
}

interface Conversation {
  id: number;
  name: string;
  role: string;
  avatar: string;
  lastMessage: string;
  lastMessageAt: Date;
  unreadCount: number;
  messages: Message[];
}

@Component({
  selector: 'app-messages',
  templateUrl: './messages.component.html',
  styleUrls: [
    '../patient-pages.scss',
    './messages.component.scss'
  ]
})
export class MessagesComponent implements OnInit {

  loading = false;
  error = '';

  selectedConversation: Conversation | null = null;
  newMessage = '';

  conversations: Conversation[] = [
    {
      id: 1,
      name: 'Dr. John Smith',
      role: 'General Practitioner',
      avatar: 'person',
      lastMessage: 'Please remember to attend your follow-up appointment.',
      lastMessageAt: new Date(),
      unreadCount: 1,
      messages: [
        {
          id: 1,
          sender: 'clinic',
          content: 'Good morning. How are you feeling after your last consultation?',
          sentAt: new Date(Date.now() - 86400000),
          read: true
        },
        {
          id: 2,
          sender: 'patient',
          content: 'I am feeling much better, thank you, Doctor.',
          sentAt: new Date(Date.now() - 82800000),
          read: true
        },
        {
          id: 3,
          sender: 'clinic',
          content: 'That is good to hear. Please remember to attend your follow-up appointment.',
          sentAt: new Date(),
          read: false
        }
      ]
    },
    {
      id: 2,
      name: 'Clinic Support',
      role: 'Patient Support',
      avatar: 'support_agent',
      lastMessage: 'Your appointment has been confirmed.',
      lastMessageAt: new Date(Date.now() - 172800000),
      unreadCount: 0,
      messages: [
        {
          id: 4,
          sender: 'clinic',
          content: 'Your appointment has been confirmed. Please arrive 15 minutes before your scheduled time.',
          sentAt: new Date(Date.now() - 172800000),
          read: true
        }
      ]
    }
  ];

  constructor(private location: Location) {}

  ngOnInit(): void {
    if (this.conversations.length > 0) {
      this.openConversation(this.conversations[0]);
    }
  }

  openConversation(conversation: Conversation): void {
    this.selectedConversation = conversation;
    conversation.unreadCount = 0;

    conversation.messages.forEach(message => {
      if (message.sender === 'clinic') {
        message.read = true;
      }
    });
  }

  sendMessage(): void {
    const content = this.newMessage.trim();

    if (!content || !this.selectedConversation) {
      return;
    }

    const message: Message = {
      id: Date.now(),
      sender: 'patient',
      content,
      sentAt: new Date(),
      read: true
    };

    this.selectedConversation.messages.push(message);
    this.selectedConversation.lastMessage = content;
    this.selectedConversation.lastMessageAt = new Date();

    this.newMessage = '';

    // Demo only: connect this action to your backend API later.
  }

  formatTime(date: Date): string {
    return new Date(date).toLocaleTimeString('en-ZA', {
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  formatDate(date: Date): string {
    return new Date(date).toLocaleDateString('en-ZA', {
      day: 'numeric',
      month: 'short'
    });
  }

  goBack(): void {
    this.location.back();
  }
}
